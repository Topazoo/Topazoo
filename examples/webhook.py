"""Lose a webhook create response and restart the worker. Python 3.9+, offline.

One account, POST /webhooks only, one job, sequential deliveries. For 24 hours
the fake API replays a successful response, including a synthetic secret
marker, when the caller repeats the same key and body.
This teaching model makes no network calls and tests no live SDK or service.
"""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


DAY = 24 * 60 * 60
# Fixed UUIDs make this run reproducible. Generate a fresh key for each new job.
KEY_A = "0a1705a6-11b7-4552-b8d5-dc11f8e333a9"
KEY_B = "4f12f91b-2d59-4f0f-84a6-cc22416965d1"
SUBACCOUNT_ID = "8f686f9b-5dc6-4d3d-9751-302bb017bd2d"
BODY = json.dumps({
    "subaccountId": SUBACCOUNT_ID,
    "url": "https://hooks.example/demo",
    "eventTypes": ["transaction.created"],
})


class FakeAPI:
    def __init__(self):
        self.requests = 0
        self.replays = {}
        self.registrations = {}

    def list_hooks(self):
        # Listing exposes IDs, never the secret returned at creation.
        return list(self.registrations)

    def create(self, key, body, now):
        self.requests += 1
        if key in self.replays:
            expires, original, reply = self.replays[key]
            if now < expires:
                if body != original:
                    raise ValueError("Same key, different request")
                return reply
        n = len(self.registrations) + 1
        hook, marker = f"hook-{n}", f"test-marker-{n}"
        self.registrations[hook] = marker
        self.replays[key] = (now + DAY, body, (hook, marker))
        return hook, marker


def schedule(path):
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE job (key TEXT, body TEXT, deadline INTEGER, "
                   "hook TEXT, marker TEXT)")
        # Time zero is the first dispatch. Persist the intent before sending.
        db.execute("INSERT INTO job VALUES (?, ?, ?, NULL, NULL)",
                   (KEY_A, BODY, DAY))
        db.commit()


def deliver(path, api, now, *, crash=None, wrong_key=False):
    # Every queue delivery starts from a fresh connection and a fake clock.
    with closing(sqlite3.connect(path)) as db:
        key, body, deadline, hook, marker = db.execute("SELECT * FROM job").fetchone()
        if hook and marker:
            return "ack"
        if now >= deadline:
            return "reconcile"
        if wrong_key:  # Deliberately broken comparison.
            key = KEY_B
        reply = api.create(key, body, now)
        if crash == "before_save":
            return "no ack"
        db.execute("UPDATE job SET hook = ?, marker = ?", reply)
        db.commit()
        if crash == "after_commit":
            return "no ack"
        return "ack"


def scenario(label, crash, restart, expected, *, wrong_key=False, list_only=False):
    api = FakeAPI()
    with TemporaryDirectory() as folder:
        path = Path(folder) / "worker.db"
        schedule(path)
        if deliver(path, api, 0, crash=crash) != "no ack":
            raise AssertionError("The first delivery should be unacknowledged")
        if list_only:
            ids = api.list_hooks()
            if ids != ["hook-1"]:
                raise AssertionError(ids)
            result = "no secret"
        else:
            result = deliver(path, api, restart, wrong_key=wrong_key)
        with closing(sqlite3.connect(path)) as db:
            hook, marker = db.execute("SELECT hook, marker FROM job").fetchone()

    # A remote registration alone cannot tell us if the receiver is usable.
    if result == "ack":
        if hook not in api.registrations or marker != api.registrations[hook]:
            raise AssertionError("Missing registration or mismatched marker")
    elif (hook, marker) != (None, None):
        raise AssertionError("An unresolved job was marked complete")
    actual = (api.requests, len(api.registrations), hook, result)
    if actual != expected:
        raise AssertionError((label, actual))
    print(f"{label:24} {api.requests:5} {len(api.registrations):5}   "
          f"{hook or '------'}   {result}")


def check_replay_window():
    # Call the fake API directly, bypassing the worker's deadline guard.
    api = FakeAPI()
    original = api.create(KEY_A, BODY, 0)
    try:
        api.create(KEY_A, BODY.replace("/demo", "/different"), 60)
    except ValueError:
        pass
    else:
        raise AssertionError("Same key accepted a changed body")
    if api.create(KEY_A, BODY, DAY - 1) != original:
        raise AssertionError("The original reply should still be available")
    if api.create(KEY_A, BODY, DAY)[0] != "hook-2":
        raise AssertionError("An unguarded retry at expiry should create a duplicate")
    print("Fake API rejected a changed body. Bypassing the deadline created hook-2.")


if __name__ == "__main__":
    print(f"{'Scenario':24} sends hooks   saved    action")
    scenario("List on restart", "before_save", 60,
             (1, 1, None, "no secret"), list_only=True)
    scenario("New key on restart", "before_save", 60,
             (2, 2, "hook-2", "ack"), wrong_key=True)
    scenario("Same key on restart", "before_save", 60,
             (2, 1, "hook-1", "ack"))
    scenario("Commit before crash", "after_commit", 60,
             (1, 1, "hook-1", "ack"))
    scenario("One second left", "before_save", DAY - 1,
             (2, 1, "hook-1", "ack"))
    scenario("At replay deadline", "before_save", DAY,
             (1, 1, None, "reconcile"))
    scenario("After replay deadline", "before_save", DAY + 1,
             (1, 1, None, "reconcile"))
    scenario("Committed, key expired", "after_commit", DAY + 1,
             (1, 1, "hook-1", "ack"))
    check_replay_window()
