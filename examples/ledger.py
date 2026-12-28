"""One payment, two writers and a reader. Python 3.9+, MySQL 8.4 on PATH.

Starts a fresh InnoDB instance in a private directory, local socket only.
No login files, network listeners, existing databases or Python drivers.
All amounts are integer cents. Run as a normal user on macOS or Linux.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from itertools import product
import os
from pathlib import Path
import re
from shutil import which
import subprocess
from tempfile import TemporaryDirectory
import time


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


@contextmanager
def database():
    if not which("mysqld") or not which("mysql"):
        raise SystemExit("Add the MySQL 8.4 bin directory to PATH first.")
    with TemporaryDirectory(prefix="two-writers-", dir="/tmp") as tmp:
        base = Path(which("mysqld")).resolve().parents[1]
        env = dict(PATH=os.environ["PATH"], HOME=tmp, TMPDIR=tmp)
        socket = tmp + "/lab.sock"
        server = ["mysqld", "--no-defaults", f"--basedir={base}", "--datadir=" + tmp + "/data",
                  "--socket=" + socket, "--pid-file=" + tmp + "/lab.pid", "--skip-log-bin",
                  "--secure-file-priv=NULL", "--skip-networking", "--mysqlx=OFF",
                  "--innodb-buffer-pool-size=32M", "--log-error=" + tmp + "/log"]
        client = ["mysql", "--no-defaults", "--no-login-paths", "--protocol=socket",
                  "--socket=" + socket, "--user=root", "--skip-reconnect",
                  "--batch", "--raw", "--skip-column-names", "--unbuffered", "--force"]
        # The passwordless lab is confined to the owner's 0700 directory.
        log = Path(tmp, "log")
        def startup_error():
            return log.read_text() if log.exists() else "Could not start the local MySQL instance."
        if subprocess.run(server + ["--initialize-insecure"], env=env).returncode:
            raise RuntimeError(startup_error())
        with subprocess.Popen(server, env=env) as proc:
            try:
                for _ in range(300):
                    if proc.poll() is not None:
                        raise RuntimeError(startup_error())
                    if Path(socket).exists() and subprocess.run(
                            client + ["-e", "SELECT 1"], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                        break
                    time.sleep(0.1)
                else:
                    raise TimeoutError("MySQL didn't start")
                yield client, env
            finally:
                proc.terminate()


@contextmanager
def session(client, env):
    with subprocess.Popen(client, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True) as proc:
        def sql(query, error=0):
            proc.stdin.write(query + ";\nSELECT 'END_OF_RESULT';\n")
            proc.stdin.flush()
            rows = []
            code = 0
            for line in proc.stdout:
                if line.strip() == "END_OF_RESULT":
                    if error is None:
                        return code
                    if code != error:
                        raise RuntimeError((query, rows, code, "expected", error))
                    return rows
                match = re.match(r"ERROR (\d+)", line)
                if match:
                    code = int(match[1])
                rows.append(line.strip())
            raise RuntimeError(("Lost connection", query, rows))

        try:
            sql("SET SESSION innodb_lock_wait_timeout=2")
            yield sql
        finally:
            proc.stdin.close()


def begin(db, level="REPEATABLE READ"):
    db("SET TRANSACTION ISOLATION LEVEL " + level)
    db("START TRANSACTION")


def fits(rows, request, payment=10000):
    return sum(map(int, rows)) + request <= payment


def observe_wait(app, db_thread, pending):
    """Use InnoDB's wait graph, not elapsed wall time, as the observation."""
    deadline = time.monotonic() + 1.8
    while not app("SELECT 1 FROM performance_schema.data_lock_waits "
                  f"WHERE REQUESTING_THREAD_ID={db_thread} LIMIT 1"):
        if pending.done() or time.monotonic() > deadline:
            raise AssertionError("Expected an InnoDB lock wait")
        time.sleep(0.01)


def compare_isolation(a, b, app, read, first, second):
    # The same two checks, then the same two inserts in the same order.
    ta = int(a("SELECT PS_CURRENT_THREAD_ID()")[0])
    tb = int(b("SELECT PS_CURRENT_THREAD_ID()")[0])
    for level in ("READ COMMITTED", "SERIALIZABLE"):
        a("TRUNCATE TABLE allocation")
        for db, amount in ((a, 7000), (b, 5000)):
            begin(db, level)
            rows = db(read)
            check(rows, [])
            check(fits(rows, amount), True)
        if level == "READ COMMITTED":
            a(first)
            b(second)
            a("COMMIT")
            b("COMMIT")
            check(sum(map(int, a(read))), 12000)
            print("READ COMMITTED, two plain checks: both inserts commit, applied 12000")
            continue

        # Both plain SELECTs now protect the same range. Confirm the first
        # insert is waiting before starting the second. Either writer can lose.
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(a, first, None)
            observe_wait(app, ta, pending)
            right = b(second, None)
            left = pending.result()
        check(sorted([left, right]), [0, 1213])
        if left:
            winner, loser, amount, request = b, a, 5000, 7000
        else:
            winner, loser, amount, request = a, b, 7000, 5000
        winner("COMMIT")
        begin(loser, level)
        rows = loser(read)
        check(rows, [str(amount)])
        check(fits(rows, request), False)
        loser("ROLLBACK")
        check(a(read), [str(amount)])
        print(f"{level}: 7000 waits, deadlock 1213, {amount} commits, "
              f"{request} retries with {10000 - amount} left and skips")

    # Existing entries for 10 and 40 bracket *both* payment IDs. Force this
    # index in the tiny fixture so an optimizer's table scan isn't the cause.
    a("INSERT INTO payment(id,cents) VALUES (25,500),(40,500)")
    scan = "SELECT cents FROM allocation FORCE INDEX(payment_id) WHERE payment_id=20"
    insert = "INSERT INTO allocation VALUES ('Y',30,200)"
    for level, targeted, split_gap, blocked in [
            ("READ COMMITTED", False, False, False),
            ("READ COMMITTED", True, False, False),
            ("SERIALIZABLE", False, False, True),
            ("SERIALIZABLE", False, True, False)]:
        a("TRUNCATE TABLE allocation")
        a("INSERT INTO allocation VALUES ('L',10,100),('R',40,100)")
        if split_gap:
            a("INSERT INTO allocation VALUES ('M',25,100)")
        begin(a, level)
        if targeted:
            check(a("SELECT cents FROM payment WHERE id=20 FOR UPDATE"), ["10000"])
        check(a(scan + (" FOR UPDATE" if targeted else "")), [])
        begin(b, "READ COMMITTED")
        if blocked:
            with ThreadPoolExecutor(max_workers=1) as pool:
                pending = pool.submit(b, insert)
                observe_wait(app, tb, pending)
                a("COMMIT")
                pending.result()
            b("COMMIT")
        else:
            b(insert)
            b("COMMIT")
            a("COMMIT")
        check(app("SELECT cents FROM allocation WHERE payment_id=30"), ["200"])
        print(f"{level} {'payment first' if targeted else 'plain'} read 20, "
              f"keys {('[10,25,40]' if split_gap else '[10,40]')}: "
              f"insert 30 {('waited for commit' if blocked else 'committed before reader')}")
    a("TRUNCATE TABLE allocation")
    a("DELETE FROM payment WHERE id IN (25,40)")


def compare_neighbors(a, b, app):
    """Return just payment 20. Probe the rows on either side and the gap before it."""
    check(a("SELECT id, cents FROM payment ORDER BY id"), ["10\t500", "20\t10000", "30\t500"])
    writer = int(b("SELECT PS_CURRENT_THREAD_ID()")[0])
    cases = [
        ("READ COMMITTED", " FOR UPDATE"),
        ("REPEATABLE READ", " FOR UPDATE"),
        ("SERIALIZABLE", ""),
        ("SERIALIZABLE", " FOR UPDATE"),
    ]
    exact = "id=20"
    bounded = "id>10 AND id<=20"
    scan = "cents=10000"  # No index on cents. Only payment 20 matches.

    def try_write(statement, should_wait):
        # A is holding its read open. For a conflict, observe B in the wait
        # graph before releasing A. Otherwise require B to finish first.
        begin(b, "READ COMMITTED")
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(b, statement + "; SELECT ROW_COUNT()")
            if should_wait:
                observe_wait(app, writer, pending)
                a("COMMIT")
            check(pending.result(), ["1"])
            if not should_wait:
                a("COMMIT")
        b("ROLLBACK")  # Each probe starts with the same three payments.

    for predicate, (level, clause) in product((exact, bounded, scan), cases):
        query = "SELECT id FROM payment WHERE " + predicate + clause
        holds_range = level != "READ COMMITTED" and predicate != exact
        busy, waited = [], []
        for key in (10, 20, 30):
            begin(a, level)
            check(a(query), ["20"])
            held = key == 20 or (predicate == scan and holds_range)
            app("START TRANSACTION")
            probe = f"SELECT cents FROM payment WHERE id={key} FOR SHARE NOWAIT"
            if held and clause:
                app(probe, 3572)
                busy.append(key)
            else:
                check(app(probe), ["10000" if key == 20 else "500"])
            app("ROLLBACK")
            try_write(f"UPDATE payment SET rev=rev+1 WHERE id={key}", held)
            if held:
                waited.append(key)
        begin(a, level)
        check(a(query), ["20"])
        try_write("INSERT INTO payment(id,cents) VALUES (15,500)", holds_range)
        print(f"{level}{clause or ' plain'}, {predicate}: FOR SHARE busy {busy}, "
              f"updates waited {waited}, insert 15 {'waited' if holds_range else 'went through'}")


def in_flight(a, b, app, insert, read):
    # The app displays committed amounts. Each SELECT gets a fresh snapshot.
    remaining = ("SELECT p.cents - COALESCE((SELECT SUM(cents) FROM allocation "
                 "WHERE payment_id=p.id),0) FROM payment p WHERE p.id=20")
    reader = int(b("SELECT PS_CURRENT_THREAD_ID()")[0])
    # InnoDB can attribute an implicit insert lock to the thread that made
    # it explicit (B). Match A by the transaction ID on its table lock.
    waiting = ("SELECT 1 FROM performance_schema.data_lock_waits "
               f"WHERE REQUESTING_THREAD_ID={reader} "
               "AND BLOCKING_ENGINE_TRANSACTION_ID IN ("
               "SELECT ENGINE_TRANSACTION_ID FROM performance_schema.data_locks "
               "WHERE THREAD_ID=PS_CURRENT_THREAD_ID() AND LOCK_TYPE='TABLE' "
               "AND OBJECT_NAME='allocation') LIMIT 1")
    for level in ("READ UNCOMMITTED", "READ COMMITTED", "REPEATABLE READ"):
        for finish in ("COMMIT", "ROLLBACK"):
            a("DELETE FROM allocation")
            begin(a)
            a(insert)
            check(a(read), ["7000"])
            begin(b, level)
            before = b(read)
            check(before, ["7000"] if level == "READ UNCOMMITTED" else [])
            committed = ["7000"] if finish == "COMMIT" else []
            locking = ""
            if level == "READ UNCOMMITTED":
                a(finish)
            else:
                # Release A only after InnoDB reports B waiting on this writer.
                with ThreadPoolExecutor(max_workers=1) as pool:
                    pending = pool.submit(b, read + " FOR UPDATE")
                    deadline = time.monotonic() + 2
                    while not a(waiting):
                        if pending.done() or time.monotonic() >= deadline:
                            raise AssertionError("No lock wait from B to A observed")
                        time.sleep(0.01)
                    # A still holds the lock, and B is waiting for it. The
                    # separate read-only session can finish its plain read.
                    check(app(remaining), ["10000"])
                    a(finish)
                    locked = pending.result()
                    check(locked, committed)
                    locking = f", FOR UPDATE waited -> {list(map(int, locked))}"
            display = app(remaining)
            check(display, ["3000" if finish == "COMMIT" else "10000"])
            after = b(read)
            check(after, [] if level == "REPEATABLE READ" else committed)
            b("ROLLBACK")
            print(f"{level}, A {finish}: A sees [7000], B plain {list(map(int, before))}"
                  f"{locking}, B plain {list(map(int, after))}, app now {display[0]}")
            if locking:
                print(f"App while B waited: 10000, after A {finish}: {display[0]}")

    # An existing row has a committed version. A new insert has none.
    a("DELETE FROM allocation")
    a(insert)
    for level in ("READ COMMITTED", "REPEATABLE READ"):
        begin(a)
        a("UPDATE allocation SET cents=5000 WHERE ref='A'")
        check(a(read), ["5000"])
        begin(b, level)
        check(b(read), ["7000"])
        a("COMMIT")
        after = b(read)
        check(after, ["5000"] if level == "READ COMMITTED" else ["7000"])
        b("ROLLBACK")
        a("UPDATE allocation SET cents=7000 WHERE ref='A'")
        print(level, "update in flight: A sees 5000, B sees 7000, after commit", after[0])


def exercise(a, b, app):
    print("MySQL", a("SELECT VERSION()")[0])
    a("CREATE DATABASE lab")
    for db in (a, b, app):
        db("USE lab")
    app("SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED")
    app("SET SESSION TRANSACTION READ ONLY")
    check(app("SELECT @@transaction_read_only, @@autocommit"), ["1\t1"])
    a("CREATE TABLE payment(id INT PRIMARY KEY, cents INT, rev INT DEFAULT 0) ENGINE=InnoDB")
    a("CREATE TABLE allocation(ref CHAR(1) PRIMARY KEY, payment_id INT, cents INT, "
      "INDEX(payment_id), FOREIGN KEY(payment_id) REFERENCES payment(id)) ENGINE=InnoDB")
    a("INSERT INTO payment(id,cents) VALUES (10,500), (20,10000), (30,500)")
    read = "SELECT cents FROM allocation WHERE payment_id=20"
    lock = "SELECT cents FROM payment WHERE id=20 FOR UPDATE"
    first = "INSERT INTO allocation VALUES ('A',20,7000)"
    second = "INSERT INTO allocation VALUES ('B',20,5000)"
    total = "SELECT SUM(cents) FROM allocation WHERE payment_id=20"

    in_flight(a, b, app, first, read)

    # B checks twice. Slide A's commit from just before to just after the second check.
    for late in (False, True):
        for level in ("READ COMMITTED", "REPEATABLE READ"):
            a("DELETE FROM allocation")
            begin(b, level)
            check(b(read), [])
            begin(a)
            if fits(a(read), 7000):
                a(first)
            if not late:
                a("COMMIT")
            observed = b(read)
            if late:
                a("COMMIT")
            visible = not late and level == "READ COMMITTED"
            check(observed, ["7000"] if visible else [])
            if fits(observed, 5000):
                b(second)
            b("COMMIT")
            check(a(total), ["7000" if visible else "12000"])
            print(level, "commit", "after" if late else "between", "reads:",
                  "[] ->", list(map(int, observed)), "applied", a(total)[0])

    # A parent lock does not change B's earlier snapshot.
    a("DELETE FROM allocation")
    begin(a)
    a(lock)
    check(a(read), [])
    begin(b)
    check(b(read), [])
    a(first)
    a("COMMIT")
    check(b(lock), ["10000"])
    check(b(read), [])
    check(b(read + " FOR UPDATE"), ["7000"])
    stale = b(read)
    check(stale, [])
    if fits(stale, 5000):  # Deliberately decide using that last stale read.
        b(second)
    b("COMMIT")
    check(a(total), ["12000"])
    print("After locking 20, plain / locking / plain: [] / [7000] / [], applied 12000")

    # At READ COMMITTED, searching an empty range locks no allocation rows.
    a("DELETE FROM allocation")
    for db in (a, b):
        begin(db, "READ COMMITTED")
    left = a(read + " FOR UPDATE")
    right = b(read + " FOR UPDATE")
    check((left, right), ([], []))
    if fits(left, 7000):
        a(first)
    if fits(right, 5000):
        b(second)
    a("COMMIT")
    b("COMMIT")
    check(a(total), ["12000"])
    print("READ COMMITTED, allocations FOR UPDATE: both saw [], applied 12000")

    # Every writer locks the existing payment before checking its allocations.
    def allocate(db, request, statement):
        payment = int(db(lock)[0])
        if not fits(db(read + " FOR UPDATE"), request, payment):
            return False
        db(statement)
        return True

    def display():
        # RC, no prior snapshot. A shared payment lock keeps participating
        # writers out until this short read transaction ends.
        app("START TRANSACTION")
        amount = int(app("SELECT cents FROM payment WHERE id=20 FOR SHARE NOWAIT")[0])
        left = amount - sum(map(int, app(read)))
        app("COMMIT")
        return left

    for level, finish in product(("READ COMMITTED", "REPEATABLE READ"), ("COMMIT", "ROLLBACK")):
        a("DELETE FROM allocation")
        begin(a, level)
        check(allocate(a, 7000, first), True)
        begin(b, level)
        b(lock + " NOWAIT", 3572)
        b("ROLLBACK")
        app("START TRANSACTION")
        app("SELECT cents FROM payment WHERE id=20 FOR SHARE NOWAIT", 3572)
        app("ROLLBACK")
        a(finish)
        check(display(), 3000 if finish == "COMMIT" else 10000)
        begin(b, level)
        applied = allocate(b, 5000, second)
        check(applied, finish == "ROLLBACK")
        b("COMMIT")
        check(a(total), ["5000" if applied else "7000"])
        check(display(), 5000 if applied else 3000)
        print(f"{level}, payment first, NOWAIT 3572, A {finish}: B retries, "
              f"{'accepts' if applied else 'skips'} 5000, applied {a(total)[0]}")

    # A reader that needs a settled answer can decline to show an amount
    # while the writer owns the payment. Read the allocations while holding
    # the same payment's shared lock. Every writer must use the protocol above.
    share = "SELECT cents FROM payment WHERE id=20 FOR SHARE NOWAIT"
    for finish in ("COMMIT", "ROLLBACK"):
        a("DELETE FROM allocation")
        begin(a, "READ COMMITTED")
        check(allocate(a, 7000, first), True)
        app("START TRANSACTION")
        app(share, 3572)
        app("ROLLBACK")

        # A different payment is still writable before A releases 20.
        begin(b, "READ COMMITTED")
        check(b("SELECT cents FROM payment WHERE id=30 FOR UPDATE NOWAIT"), ["500"])
        check(b("SELECT cents FROM allocation WHERE payment_id=30 FOR UPDATE"), [])
        b("INSERT INTO allocation VALUES ('C',30,200)")
        b("COMMIT")
        check(app("SELECT cents FROM allocation WHERE payment_id=30"), ["200"])

        a(finish)
        left = display()
        check(left, 3000 if finish == "COMMIT" else 10000)
        print(f"Reader on 20: busy 3572. Payment 30 committed. After {finish}: {left} left.")

    # Claim the version in the same transaction as the allocation.
    a("DELETE FROM allocation")
    for db in (a, b):
        begin(db)
        check(db("SELECT rev FROM payment WHERE id=20"), ["0"])
        check(db(read), [])
    bump = "UPDATE payment SET rev=rev+1 WHERE id=20 AND rev=0"
    check(a(bump + "; SELECT ROW_COUNT()"), ["1"])
    a(first)
    a("COMMIT")
    check(b(bump + "; SELECT ROW_COUNT()"), ["0"])
    b("ROLLBACK")
    check(b(read), ["7000"])
    print("Version: 0 rows changed, retry sees 3000 left")

    compare_isolation(a, b, app, read, first, second)
    compare_neighbors(a, b, app)


if __name__ == "__main__":
    with database() as config, session(*config) as a, session(*config) as b, session(*config) as app:
        exercise(a, b, app)
