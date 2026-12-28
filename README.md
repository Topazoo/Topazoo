<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/card-header-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-header.webp">
  <img src="assets/card-header.webp" width="100%" alt="Peter Swanson, @Topazoo">
</picture>

I’m Peter, a staff engineer at [Astrada](https://astrada.co) in San Francisco. I own the full stack, focusing on [card enrollment](https://docs.astrada.co/docs/quick-start-card-enrollment), [bank linking](https://docs.astrada.co/docs/quick-start-bank-linking), transaction matching and expense automation.

I started in payments at **Synapse** in 2019. Here’s what one dinner looked like at my next three jobs.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="assets/payments-mobile-light.webp">
  <source media="(max-width: 600px)" srcset="assets/payments-mobile.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/payments-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/payments.webp">
  <img src="assets/payments.webp" width="100%" alt="Illustrative dinner. At Marqeta (2021–2024), I advanced from Software Engineer II to Senior Software Engineer to Staff Engineer. A $50 authorization clears for $60 after a tip. Imprint, Staff Engineer (2024–2025). A $20 payment leaves $40. At a sample daily rate of 0.075%, one day of interest is $0.03. Astrada, Staff Engineer (2025–present). An expense app codes the $60 dinner to 6100 · Meals.">
</picture>

Pay by debit and the restaurant may have a choice of networks. At **Marqeta**, I led the [Regulation II](https://www.federalreserve.gov/newsevents/pressreleases/bcreg20221003a.htm) code changes, working with Product, Production Support, management and engineers at each network. On [PULSE](https://www.pulsenetwork.com/public/pulse-payments-network/), we had to [match the final charge, tip included, to the original authorization](https://www.marqeta.com/docs/developer-guides/gateway-jit-funding-scenarios).

Now put dinner and a financed sofa on the same credit card. **Where does your &#36;20 payment go?**

At **Imprint**, I designed [Crate & Barrel’s](https://media-assets.imprint.co/partners/cbh/legal/rewards-terms-en#page=2) deferred-interest ledger and a preview showing cardholders how much goes toward interest and principal. In a company-wide demo, I walked through how [crediting a payment to January](notes/backdated-payments.md) could change April’s split.

I led a live database migration of Imprint’s credit card ledger with no downtime to keep balances accurate as transactions came in.

<details>
<summary><strong>Counting the &#36;20 exactly once</strong></summary>

Did the copied balance already include the payment?

| Copied balance | Still to apply | Final balance |
| ---: | ---: | ---: |
| &#36;60 | &#36;20 | **&#36;40** |
| &#36;40 | &#36;0 | **&#36;40** |

Imprint wrote about the [original ledger](https://tech.imprint.co/how-imprint-build-card-issuing-platform/) and the [later architecture](https://tech.imprint.co/how-imprint-works/). For concurrent writes, we chose [MySQL’s `SELECT … FOR UPDATE`](notes/ledger-locks.md).

</details>

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> Astrada SDKs and sandbox

Your card network and bank both report dinner. Your expense report needs **one line for &#36;60**.

After talking with our go-to-market team, I designed the [sandbox](https://docs.astrada.co/docs/sandbox-environment) and led development of [four SDKs](https://docs.astrada.co/docs/backend-sdks) to make that first integration easy. You can [enroll a test card](https://docs.astrada.co/docs/sandbox-card-enrollment) and run dinner through your app without spending a dollar.

<details>
<summary>Follow dinner through the API</summary>

In [TypeScript](https://github.com/FidelLimited/astrada-typescript), [Python](https://github.com/FidelLimited/astrada-python), [Java](https://github.com/FidelLimited/astrada-java) or [PHP](https://github.com/FidelLimited/astrada-php), follow [the purchase](https://docs.astrada.co/docs/transaction) from `PENDING` to `SETTLED`, link a bank account and [check for a matching bank posting](https://docs.astrada.co/docs/use-cases).

I expanded the sandbox from transaction simulations to match the production API. I also work with infrastructure engineers to audit, deploy and maintain our Visa, Mastercard and Amex feeds and our Plaid integration.

</details>

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> Engineering notes

Open a diagram for runnable code and sample data.

<p>
<a href="notes/ledger-locks.md">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/reads-phone-light.svg">
  <source media="(max-width: 640px)" srcset="assets/reads-phone.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/reads-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/reads.svg">
  <img src="assets/reads.svg" width="100%" alt="You can lock the payment with FOR UPDATE. With plain reads, the second worker sees $0 then $70 and stops. A stale snapshot shows $0 twice and the workers apply $120 to a $100 payment.">
</picture>
</a>
</p>

What if January’s payment arrives in April?

<p>
<a href="notes/backdated-payments.md">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/closes-phone-light.svg">
  <source media="(max-width: 640px)" srcset="assets/closes-phone.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/closes-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/closes.svg">
  <img src="assets/closes.svg" width="100%" alt="You can replay from the January 15 effective date. On April 2, append a $40 payment and interest credits of 40¢, 20¢ and 40¢ alongside the original January, February and March charges of $1, 20¢ and 50¢. The original March 31 statement is $51.70. The corrected balance is $10.70.">
</picture>
</a>
</p>

The webhook exists, but you lost the reply. Can you recover the signing secret?

<p>
<a href="notes/safe-retries.md">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/webhook-phone-light.svg">
  <source media="(max-width: 640px)" srcset="assets/webhook-phone.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/webhook-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/webhook.svg">
  <img src="assets/webhook.svg" width="100%" alt="Save the key first. After a crash, listing finds one webhook but no secret. A new key creates a second webhook. You can recover the original secret by replaying with the same key.">
</picture>
</a>
</p>

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> deckd for Stream Deck

<p>
<a href="https://topazoo.github.io/deckd/">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/deckd-desk-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/deckd-desk.webp">
  <img src="assets/deckd-desk.webp" width="100%" alt="Open the deckd demo. A Stream Deck shows a cache hit in 2 ms and a miss via Origin in 84 ms beside an exploded key. The readings are examples.">
</picture>
</a>
</p>

I built [deckd](https://github.com/Topazoo/deckd) to explore diagrams from Codex and Claude Code one key at a time.

**[Try the demo](https://topazoo.github.io/deckd/)** · Tap **Origin** to trace a cache miss.

<details>
<summary>When you and the host both press Mute</summary>

A toggle could turn your mic back on. If the host mutes you first, deckd [leaves the mic alone](https://github.com/Topazoo/deckd/blob/main/internal/actions/callpress_test.go#L123-L134).

</details>

[Install on macOS](https://github.com/Topazoo/deckd#install) · [Build your own key](https://github.com/Topazoo/deckd/blob/main/sdk/README.md)

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> ClaudeNavi

<p>
<a href="assets/navi-agents.jpg">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/navi-desk-mobile-light.webp">
  <source media="(max-width: 640px)" srcset="assets/navi-desk-mobile.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/navi-desk-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/navi-desk.webp">
  <img src="assets/navi-desk.webp" width="100%" alt="Illustration of Pulse with five coding sessions. Codex needs permission to push while Claude Code runs tests. Open the original widget screenshot.">
</picture>
</a>
</p>

[ClaudeNavi](https://github.com/Topazoo/homebrew-claudenavi) shows me [which of five coding sessions needs attention](assets/navi-agents.jpg) without switching terminals.

<details>
<summary>How your Navi reacts to test failures</summary>

Failing tests can start a battle. Get them passing to earn one of **25 Battle Chips**.

<p align="center">
  <a href="assets/navi-agents.jpg"><img src="assets/navi-sessions.jpg" width="326" align="middle" alt="Enlarge Pulse’s widget with five sample coding sessions. The API project is waiting for permission to push."></a>
  <a href="assets/navi-phantom.webp"><img src="assets/navi-phantom.webp" width="346" align="middle" alt="Enlarge the scene where Vex lands a three-hit combo against Phantom"></a>
</p>

Switch from Vex to Pulse and your progress comes with you. Conversations stay in SQLite.

<p align="center">
  <a href="assets/navi-pulse.webp"><img src="assets/navi-pulse.webp" width="23%" align="middle" alt="Pulse, in blue armor"></a>
  <a href="assets/navi-vex.webp"><img src="assets/navi-vex.webp" width="23%" align="middle" alt="Vex, in a red cape"></a>
  <a href="assets/navi-volt.webp"><img src="assets/navi-volt.webp" width="23%" align="middle" alt="Volt, in gold and white armor"></a>
  <a href="assets/navi-glitch.webp"><img src="assets/navi-glitch.webp" width="23%" align="middle" alt="Glitch, with a pixelated purple cape"></a>
</p>

The app’s source is private.

</details>

[Install with Homebrew](https://github.com/Topazoo/homebrew-claudenavi#install) · [Meet all eight Navis](https://github.com/Topazoo/homebrew-claudenavi#meet-your-navi) · [How it works](https://github.com/Topazoo/homebrew-claudenavi#how-it-works)

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> Chihuagenics for Mewgenics

<p>
<a href="https://www.nexusmods.com/mewgenics/mods/630">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/chihuagenics-mobile-light.webp">
  <source media="(max-width: 640px)" srcset="assets/chihuagenics-mobile.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/chihuagenics-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/chihuagenics.webp">
  <img src="assets/chihuagenics.webp" width="100%" alt="Chihuagenics cover art beside a red collar with a gold tag engraved Fred. Open the mod on Nexus Mods.">
</picture>
</a>
</p>

My long-haired Chihuahua, **Fred**, inspired me to turn the cats in *Mewgenics* into [a pack of Chihuahuas](https://www.nexusmods.com/mewgenics/mods/630?tab=images).

<details>
<summary>How do you keep 95 tail mutations intact?</summary>

I put the extra fur on a separate layer so the original tails could still move. I checked all 95 mutations before and after conversion.

The installer rebuilds the mod from your Steam copy. Under Wine, all **7,686 replacement files** matched the reference build byte for byte.

</details>

[View Chihuagenics on Nexus Mods](https://www.nexusmods.com/mewgenics/mods/630)

## Other projects

- **[Cowbrick Games](https://cowbrickgames.com/)** · I designed the backend for [Tiles’ daily puzzles](https://cowbrickgames.com/tiles#puzzles-title), social features and in-app purchases.
- **[Personal finance app](assets/finance-preview.png)** · My Flutter app reconciles card and bank activity through Astrada. The screenshot uses sample data.

<details>
<summary><strong>Tools and libraries</strong></summary>

- [Flongo Framework](https://github.com/Topazoo/Flongo-Framework#sample-app) · A Flask and MongoDB API with a [Flutter client](https://github.com/Topazoo/Flongo-Stack).
- [Windows Event Coverage](https://github.com/Topazoo/windows-event-coverage#analyze-synthetic-examples-offline) · Track unreadable channels and retry missed events.
- [BiosBench Evidence](https://github.com/Topazoo/biosbench-evidence#quick-start) · Check firmware reports against expected byte changes.

</details>

[LinkedIn](https://www.linkedin.com/in/peter-swanson-37ba2116a/) · [Python packages](https://pypi.org/user/topazoo/) · [All repositories](https://github.com/Topazoo?tab=repositories)

<img src="assets/footer.svg" alt="" width="100%">
