# Replaying a ledger without rewriting history

**You can replay the ledger from the payment’s effective date and append only the differences.** That leaves every original entry intact, including the charges on the statement the cardholder received.

A &#36;40 payment arrives on April 2, effective January 15. Record both dates. Start with the balance just before January 15 and replay the transactions in the order they took effect.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/backdated-motion-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/backdated-motion.svg">
  <img src="../assets/backdated-motion.svg" width="580" alt="Replay from January 15 and append interest credits of 40¢, 20¢ and 40¢. The $40 payment and $1 interest credit bring the March balance from $51.70 to $10.70. A duplicate adds nothing. A void restores the original balance.">
</picture>
</p>

## Why did a &#36;40 payment reduce the balance by &#36;41?

In the [sample ledger](../examples/backdated.py), the cardholder spends &#36;100 in January, pays &#36;80 in February and spends &#36;30 in March. For simplicity, the example charges 1% on positive principal at each month’s close, rounded down to the nearest cent. Interest earns no interest.

| Close | Principal | Interest |
| --- | ---: | ---: |
| Jan | &#36;100 → &#36;60 | 100¢ → 60¢ |
| Feb | &#36;20 → −&#36;20 | 20¢ → 0¢ |
| Mar | &#36;50 → &#36;10 | 50¢ → 10¢ |

For each month, subtract the interest already posted, including earlier corrections, from the recalculated amount. February’s original charge was only 20¢, so the total credit comes to **40¢ + 20¢ + 40¢ = &#36;1**.

Deliver the same payment event twice, then void the payment. You’ll see these interest entries in the journal.

```text
            Jan   Feb   Mar
Apr 2      −40¢  −20¢  −40¢
Duplicate     no new entries
Apr 4 void +40¢  +20¢  +40¢
```

The April 4 void uses the payment’s original effective date and the opposite amount. That reverses the payment and all three corrections. A new &#36;40 debit dated April 4 would leave March at &#36;10.70.

## Which March balance is right?

The March statement still says &#36;51.70. Even after the void, you can reconstruct the April 2 view of March. Include only entries effective by March 31 and recorded by April 2.

| Known on | March 31 balance |
| --- | ---: |
| March 31 | &#36;51.70 |
| April 2 | &#36;10.70 |
| April 4 | &#36;51.70 |

[Run the example](../examples/backdated.py) · `python3 examples/backdated.py`

[Back to profile](../README.md) · [One payment, two writers and a reader](ledger-locks.md) · [The webhook exists. Where’s the secret?](safe-retries.md)

<img src="../assets/footer.svg" alt="" width="100%">
