# One payment, two writers and a reader

At Imprint, **we chose `SELECT … FOR UPDATE` in MySQL**. In this [sample ledger](../examples/ledger.py), you can lock the payment you’re splitting and let work on other payments continue.

A cardholder pays **&#36;100**. One worker tries to put &#36;70 toward a financing plan. Another wants to apply &#36;50 to the regular balance. While the &#36;70 is pending, what should the app show?

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/ledger-motion-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/ledger-motion.svg">
  <img src="../assets/ledger-motion.svg" width="580" alt="While the $70 write holds the payment lock, the app shows Updating and the $50 request waits to retry. Before the retry, committing leaves $30. Rolling back leaves $100.">
</picture>
</p>

## Why show “Updating” when you can read the balance?

Pause the first writer after its [`INSERT` locks the new row](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html). The second writer’s `SELECT … FOR UPDATE` on that row [has to wait](https://dev.mysql.com/doc/refman/8.4/en/performance-schema-data-lock-waits-table.html). The app’s plain `SELECT` at `READ COMMITTED` returns **&#36;100** immediately.

That’s the last committed amount. A moment later it could be &#36;30. If your app calls that money *available*, the distinction matters.

## Which row should you lock?

Try locking just the allocations before either insert. At read committed, both writers find **no rows to lock**. Both insert. You’ve applied **&#36;120 to a &#36;100 payment.**

The payment row already exists. You can have each writer lock it by primary key before checking allocations. Keep both steps and the insert in one short transaction.

```sql
START TRANSACTION;

SELECT cents FROM payment
WHERE id = 20 FOR UPDATE;

SELECT cents FROM allocation
WHERE payment_id = 20
FOR UPDATE;
```

The writer subtracts the existing allocations, inserts only if the request fits, then commits. A competing writer can wait or use `NOWAIT` and retry the whole transaction.

Your app can check that same payment with [`FOR SHARE NOWAIT`](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html). If the writer holds the lock, MySQL returns error `3572` immediately. Roll back, show **Updating** and retry. Otherwise, read the allocations at read committed and release the shared lock right away.

| First &#36;70 | App | Next &#36;50 |
| --- | --- | --- |
| &#36;70 pending | Updating | Retry later |
| &#36;70 committed | &#36;30 left | Skip |
| &#36;70 canceled | &#36;100 left | Apply |

The shared lock briefly delays writes to this payment. Once it’s released the balance can change again, so each writer checks for itself.


## What did `SERIALIZABLE` cost?

You can see what the isolation level changes by running the same test twice without locking the payment first. Both writers start explicit transactions, see &#36;0 applied with a plain `SELECT`, then try to insert &#36;70 and &#36;50 in that order.

| MySQL isolation | Result in this run |
| --- | --- |
| Read committed | Both commit · &#36;120 |
| Serializable | Deadlock, retry · &#36;70 |

At [serializable isolation](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html), both reads protected the same index range. The &#36;70 insert waited for the other reader. When the &#36;50 writer also tried to insert, each needed the other to release its lock. InnoDB [broke the deadlock](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html) by aborting the &#36;50 transaction with error `1213`.

Either writer could have lost. This time the &#36;70 committed. On retry, the second writer saw &#36;30 left and skipped the &#36;50. If you retry only the insert, you’re back at &#36;120.

### Why did the app say “Updating” on a different payment?

Put a &#36;5 payment on either side of the &#36;100 payment. Look up the &#36;100 by primary key (`id = 20`) and you can still read and update both neighbors in all four cases below.

Now change the filter to `cents = 10000`. Only payment **20** matches. With no index on `cents`, MySQL [scans all three rows](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html). Leave that transaction open. In separate sessions, try the app’s `FOR SHARE NOWAIT` check and an `UPDATE` on each neighbor.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/lock-range-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/lock-range.svg">
  <img src="../assets/lock-range.svg" width="580" alt="The unindexed search returns only payment 20. On payments 10 and 30, read committed with FOR UPDATE lets the app read $5 and the writer proceed. A plain serializable SELECT lets the app read $5 but delays the writer. FOR UPDATE at repeatable read or serializable makes the app show Updating and delays the writer.">
</picture>
</p>

At `SERIALIZABLE`, the plain `SELECT` holds [shared locks](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-shared-exclusive-locks). The app can still read both &#36;5 payments while the writer waits. Add `FOR UPDATE` to the same query and the locks become exclusive. The app gets error `3572` on both neighbors.

At `READ COMMITTED`, the scan releases the locks on both neighbors. You can skip the scan entirely by looking up payment 20 by primary key.

### What if the row doesn’t exist yet?

Suppose the only entries in the `payment_id` index are **10** and **40**. Look for allocations on payment **20** in one session. Can you add one for **30** in another?

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/allocation-gap-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/allocation-gap.svg">
  <img src="../assets/allocation-gap.svg" width="580" alt="Reading payment 20 with an explicit payment lock at read committed lets payment 30 proceed. With keys 10 and 40, a serializable read locks the gap containing 30. Adding key 25 lets 30 proceed again.">
</picture>
</p>

The example pins the query to the `payment_id` index. The serializable read protects the [gap](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-gap-locks) containing both IDs. The insert at 30 waits until the reader commits. Add an entry for **25** and rerun the same query. Now the gap ends at 25, and you can insert at 30 before the reader finishes.

Locking the payment first at read committed let 30 proceed in the original layout. The price is that **every writer must follow the same rule**. Serializable protected the total even with plain reads, but in this test it also delayed unrelated work.


<details>
<summary>How can a double-check bring the bug back?</summary>

In a separate run at `REPEATABLE READ`, the second writer read the allocations three times in one transaction.

| Query | Applied |
| --- | ---: |
| Plain, before commit | &#36;0 |
| Locking, waits for commit | &#36;70 |
| Plain, after commit | &#36;0 |

The [locking read](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) saw the current row. It didn’t refresh the earlier snapshot. If you base the decision on the last plain read, the &#36;50 goes through and the total hits &#36;120 again.

</details>

<details>
<summary>Dirty reads, phantom reads and stale snapshots</summary>

Run a plain query while the &#36;70 is pending, then repeat it after commit. Each cell shows how much the reader sees **already applied**.

| Isolation level | Before → After |
| --- | --- |
| Read uncommitted | &#36;70 → &#36;70 |
| Read committed | &#36;0 → &#36;70 |
| Repeatable read | &#36;0 → &#36;0 |

**Dirty read.** At read uncommitted, you can see the &#36;70 before it’s final. Roll back the write and the &#36;70 disappears.

**Phantom read.** At read committed, a new row appeared on the second check. If the first writer commits just after that check, both reads miss it.

**Stale snapshot.** At repeatable read, both checks used the [same snapshot](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html). In a separate run, both workers checked the total and then wrote different rows. Each insert fit the balance its writer saw, yet together they exceeded it. That’s write skew.

</details>

<details>
<summary>What if the first writer updates an existing row?</summary>

Change an existing allocation from &#36;70 to &#36;50. While the change is pending, the second worker can read the previous version. A new insert has no previous version.

| Isolation level | Before → After |
| --- | --- |
| Read committed | &#36;70 → &#36;50 |
| Repeatable read | &#36;70 → &#36;70 |

</details>

<details>
<summary>What if both writers check a version instead?</summary>


**Check a version.** Both read version 0. Each must claim it in the same transaction as the insert.

```sql
UPDATE payment
SET rev = rev + 1
WHERE id = 20 AND rev = 0;
```

The first writer updates one row. The second updates zero, rolls back and rereads.

</details>

<details>
<summary>Why can you update row 10 while an insert at 15 has to wait?</summary>

Try both filters against primary keys **10**, **20** and **30** in the `payment` table. Both return only 20, and you can update 10 and 30 immediately in every run. Now try inserting **15**.

| First read | `id = 20` | `10 < id AND id <= 20` |
| --- | --- | --- |
| Read committed · `FOR UPDATE` | Inserted | Inserted |
| Repeatable read · `FOR UPDATE` | Inserted | Waited |
| Serializable · plain `SELECT` | Inserted | Waited |
| Serializable · `FOR UPDATE` | Inserted | Waited |

In the three runs that waited, the range scan took a [next-key lock](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-next-key-locks) on 20. It covered **20 and the gap before it**. Row 10 sat just outside that lock.

</details>

[Run the example](../examples/ledger.py) · `python3 examples/ledger.py` starts three sessions in a private, temporary InnoDB instance. Requires MySQL 8.4 tools on macOS or Linux.

[Back to profile](../README.md) · [Backdated payments](backdated-payments.md) · [The webhook exists. Where’s the secret?](safe-retries.md)

<img src="../assets/footer.svg" alt="" width="100%">
