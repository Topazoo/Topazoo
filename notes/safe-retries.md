# The webhook exists. Where’s the secret?

**You can retry a webhook registration safely by saving the idempotency key and request body with the job before the first send.** If the worker crashes, its replacement can reuse both while the key is still valid.

At 9:00 your worker registers a webhook and crashes before saving the reply. At 9:01 you find exactly one webhook at the right URL. You still can’t verify a single delivery. [Only the create response contains the secret.](https://docs.astrada.co/docs/cookbook-webhook-per-subaccount)

After a successful create, Astrada [replays the original response body](https://docs.astrada.co/docs/backend-sdks#retry-a-create-safely). The [offline example](../examples/webhook.py) assumes that includes the secret. It uses a fake API and a stand-in value to test recovery.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/retries-motion-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/retries-motion.svg">
  <img src="../assets/retries-motion.svg" width="580" alt="After the first worker loses its reply, a new key creates a second webhook. The saved key recovers the first secret. A crash after saving requires no further API call.">
</picture>
</p>

## Move the crash by one line

After each restart, check that the saved ID and secret marker belong to the same registration.

```text
persist_job(key, body)
id, tag = create(key, body)
    ↓ crash A
save(id, tag)
commit()
    ↓ crash B
acknowledge_job()
```

| Restart | Creates sent | Hooks |
| --- | ---: | ---: |
| A, new key | 2 | 2 |
| A, same key | 2 | 1 |
| B, skip | 1 | 1 |

<details>
<summary>How does a second worker recover the reply?</summary>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/same-key-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/same-key.svg">
  <img src="../assets/same-key.svg" width="620" alt="At 9:00 and 9:01 two workers use the same saved key to get the same webhook ID.">
</picture>
</p>

Registration is one of [seven create operations with idempotent retries](https://docs.astrada.co/docs/backend-sdks#retry-a-create-safely). Keep the account, method, path, key and body the same. An SDK can reuse the key within one call. Your job carries it across restarts.

After A, replay the saved key and body to recover `hook-1` and its marker. A fresh key creates `hook-2`. After B, the reply is already saved, so you can acknowledge the job without another API call.

</details>

## One second makes a difference

| Delay after A | Pair saved |
| --- | --- |
| 23h 59m 59s | Original |
| 24h | None |

Both runs leave one webhook. At 24 hours the worker stops before sending. Bypass that check and the fake API creates a second webhook.

In a real job, stop early enough to allow for network delay. If you can’t recover the secret, save and verify a replacement before retiring the original webhook.

`python3 examples/webhook.py`

[Back to profile](../README.md) · [One payment, two writers and a reader](ledger-locks.md) · [Backdated payments](backdated-payments.md)

<img src="../assets/footer.svg" alt="" width="100%">
