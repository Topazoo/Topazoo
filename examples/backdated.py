"""A fictional 2025 account, offline with Python 3.9+. All amounts are cents.

At each of three closes charge 1% of positive net principal, rounded down.
Interest never earns interest. Dates represent end-of-day snapshots.
"""
from collections import deque
from dataclasses import dataclass, replace
from datetime import date


JAN, FEB, MAR = CLOSES = (date(2025, 1, 31), date(2025, 2, 28), date(2025, 3, 31))
APR2, APR4 = date(2025, 4, 2), date(2025, 4, 4)


@dataclass(frozen=True)
class Entry:
    source: str
    effective: date
    recorded: date
    cents: int
    kind: str = "principal"


def balance(journal, through, known):
    return sum(e.cents for e in journal if e.effective <= through and e.recorded <= known)


def replay(journal, start, recorded, source):
    closes = [day for day in CLOSES if start <= day <= recorded]
    if not closes:
        return journal

    # Reconstruct principal just before start. Sort a copy of the affected
    # events by effective date, leaving the journal in recording order.
    principal = 0
    events = []
    booked = dict.fromkeys(closes, 0)
    for e in journal:
        if e.kind == "interest":
            if e.effective in booked:
                booked[e.effective] += e.cents  # Includes prior corrections.
        elif e.effective < start:
            principal += e.cents
        elif e.effective <= closes[-1]:
            events.append(e)

    pending = deque(sorted(events, key=lambda e: e.effective))
    for close in closes:
        while pending and pending[0].effective <= close:
            principal += pending.popleft().cents
        delta = max(0, principal) // 100 - booked[close]
        if delta:
            journal += (Entry(source, close, recorded, delta, "interest"),)
    return journal


def post(journal, event):
    for e in journal:
        if e.kind == "principal" and e.source == event.source:
            if (e.effective, e.cents) != (event.effective, event.cents):
                raise ValueError("Same event ID with different terms")
            return journal
    if journal and event.recorded < journal[-1].recorded:
        raise ValueError("Append in recording order")
    return replay(journal + (event,), event.effective, event.recorded, event.source)


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def run():
    journal = ()
    for close, (source, day, cents) in zip(CLOSES, [
        ("charge-1", date(2025, 1, 1), 10000),
        ("payment-1", date(2025, 2, 10), -8000),
        ("charge-2", date(2025, 3, 10), 3000),
    ]):
        journal = post(journal, Entry(source, day, day, cents))
        journal = replay(journal, close, close, "close")

    late = Entry("payment-2", date(2025, 1, 15), APR2, -4000)
    revised = post(journal, late)
    check(revised[:len(journal)], journal)
    check(post(revised, late), revised)
    void = Entry("void-" + late.source, late.effective, APR4, -late.cents)
    final = post(revised, void)
    check(final[:len(revised)], revised)
    check(post(final, replace(late, recorded=APR4)), final)
    check(post(final, void), final)
    check(replay(final, late.effective, APR4, "repeat"), final)

    # A payment effective on the February close includes that day, skips January.
    february = post(journal, replace(late, effective=FEB))
    changes = february[len(journal) + 1:]
    check([(e.effective, e.cents) for e in changes], [(FEB, -20), (MAR, -40)])

    # Query all three histories from the same final journal.
    print("Known on    Interest entries added (cents)    March 31 balance")
    previous = date.min
    for day, expected, total in [
        (MAR, (100, 20, 50), 5170),
        (APR2, (-40, -20, -40), 1070),
        (APR4, (40, 20, 40), 5170),
    ]:
        changes = tuple(e.cents for e in final if e.kind == "interest"
                        and previous < e.recorded <= day)
        check(changes, expected)
        amount = balance(final, through=MAR, known=day)
        check(amount, total)
        print(f"{day}  {str(changes):32}  ${amount // 100}.{amount % 100:02}")
        previous = day

    # Counterfactual branch. A current debit leaves the old closes untouched.
    debit = post(revised, Entry("new-charge", APR4, APR4, 4000))
    check(len(debit), len(revised) + 1)
    check(balance(debit, MAR, APR4), 1070)
    print("Redeliveries added no rows. An April debit left March at $10.70.")


if __name__ == "__main__":
    run()
