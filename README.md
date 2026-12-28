<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/card-header-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-header.webp">
  <img src="assets/card-header.webp" width="100%" alt="Peter Swanson, @Topazoo">
</picture>

I’m Peter, a staff software engineer at [Astrada](https://astrada.co) in San Francisco. I own the full stack and spend most of my time on [card enrollment](https://docs.astrada.co/docs/quick-start-card-enrollment), [bank account linking](https://docs.astrada.co/docs/quick-start-bank-linking), transaction matching, and expense automation.

I got my start in payments at **Synapse** in 2019. Here’s one dinner as seen from three jobs I’ve had since.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="assets/payments-mobile-light.webp">
  <source media="(max-width: 600px)" srcset="assets/payments-mobile.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/payments-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/payments.webp">
  <img src="assets/payments.webp" width="100%" alt="Illustrative dinner. At Marqeta (2021–2024), I advanced from Software Engineer II to Senior Software Engineer to Staff Engineer. A $50 authorization clears for $60 after a tip. Imprint, Staff Engineer (2024–2025). A $20 payment leaves $40. At a sample daily rate of 0.075%, one day of interest is $0.03. Astrada, Staff Engineer (2025–present). An expense app codes the $60 dinner to 6100 · Meals.">
</picture>

The restaurant runs your card for &#36;50. You add a &#36;10 tip. When the final &#36;60 charge comes through, the processor [matches it to the original &#36;50 authorization](https://www.marqeta.com/docs/developer-guides/gateway-jit-funding-scenarios).

If you pay by debit, the restaurant may have a choice of networks to process the purchase. At **Marqeta**, I led the [Regulation II](https://www.federalreserve.gov/newsevents/pressreleases/bcreg20221003a.htm) changes that let us handle both the initial authorization and the final charge on the [PULSE debit network](https://www.pulsenetwork.com/public/pulse-payments-network/).

Say you put dinner on a credit card. If it’s the only charge, a &#36;20 payment leaves &#36;40. Now add a sofa on a financing plan. **How much of that &#36;20 goes toward the sofa?**

At **Imprint**, I designed the [Crate & Barrel](https://media-assets.imprint.co/partners/cbh/legal/rewards-terms-en#page=2) deferred-interest ledger so each qualifying purchase could carry its own terms, including the APR. I also designed a payment preview and presented it to the whole company. Cardholders could see how the payment was split across owed interest and principal balances.

I led a live database migration of Imprint’s credit card ledger with no downtime to keep balances accurate as transactions came in.

<details>
<summary><strong>A balance check for payments in flight</strong></summary>

Say the &#36;20 payment arrives just as you copy the dinner balance to the new ledger. Does the copy already include the payment?

| Copied balance | Still to apply | Final balance |
| ---: | ---: | ---: |
| &#36;60 | &#36;20 | **&#36;40** |
| &#36;40 | &#36;0 | **&#36;40** |

Either way, the payment counts once and the cardholder owes **&#36;40**.

Imprint’s engineering team wrote about the [original ledger](https://tech.imprint.co/how-imprint-build-card-issuing-platform/) and the [later architecture](https://tech.imprint.co/how-imprint-works/).

For concurrent writes, we chose MySQL’s `SELECT … FOR UPDATE`. You can [run a sample ledger with two writers](notes/ledger-locks.md) to see which reads have to wait.

</details>

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> Astrada SDKs and sandbox

Dinner can show up twice, once from the card network and once from your linked bank account. Your expense report needs **one line for &#36;60**.

I led development of Astrada’s [TypeScript](https://github.com/FidelLimited/astrada-typescript), [Python](https://github.com/FidelLimited/astrada-python), [Java](https://github.com/FidelLimited/astrada-java) and [PHP](https://github.com/FidelLimited/astrada-php) SDKs. With [any of the four](https://docs.astrada.co/docs/backend-sdks), you can follow [the purchase](https://docs.astrada.co/docs/transaction) from `PENDING` to `SETTLED`, link a bank account and check whether Astrada [matched the bank posting](https://docs.astrada.co/docs/use-cases) to the card charge.

I designed the [sandbox](https://docs.astrada.co/docs/sandbox-environment) for transaction simulations and expanded it to match the production API. You can [enroll a test card](https://docs.astrada.co/docs/sandbox-card-enrollment) and run the dinner through your app before anyone spends a dollar.

Behind those APIs, I work with infrastructure engineers to audit, deploy and maintain our Visa, Mastercard and Amex transaction feeds and our Plaid integration.

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> Engineering notes

These experiments use sample data. Open any one to see the code and the trade-offs.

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

You can make one writer wait. What happens to three months of interest when a January payment turns up in April?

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

You can ignore a duplicate payment event. When you retry a webhook registration, you need the original signing secret.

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

**[Try the demo](https://topazoo.github.io/deckd/)** · A cache hit takes **2 ms**. Tap **Origin** to follow the **84 ms** miss.

I built [deckd](https://github.com/Topazoo/deckd) so Codex and Claude Code could draw diagrams I can explore one key at a time. On calls, I use the same deck to control my mic.

<details>
<summary>When you and the host both press Mute</summary>

If the host gets there first, a simple toggle could turn your mic back on. The key remembers that you pressed **Mute**. If the call already reports that you’re muted, deckd leaves the mic alone. [See the test for that timing](https://github.com/Topazoo/deckd/blob/main/internal/actions/callpress_test.go#L123-L134).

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

**[See the widget](assets/navi-agents.jpg)** · Codex needs permission to push. Claude Code is running tests in another project.

I built [ClaudeNavi](https://github.com/Topazoo/homebrew-claudenavi) to track up to five coding sessions in one desktop widget. You can see which one needs your attention without switching terminals.

<details>
<summary>How your Navi reacts to test failures</summary>

When a test fails, a local daemon sends a line in the character’s voice to the Tauri widget. A more specific reply replaces it if it passes the dialogue checks. A string of errors can start a battle. Get the tests passing and you can earn one of **25 Battle Chips**.

<p align="center">
  <a href="assets/navi-agents.jpg"><img src="assets/navi-sessions.jpg" width="326" align="middle" alt="Enlarge Pulse’s widget with five sample coding sessions. The API project is waiting for permission to push."></a>
  <a href="assets/navi-phantom.webp"><img src="assets/navi-phantom.webp" width="346" align="middle" alt="Enlarge the scene where Vex lands a three-hit combo against Phantom"></a>
</p>

Switch from Vex to Pulse and your progress comes with you. ClaudeNavi saves your conversation in SQLite so you can pick up where you left off.

<p align="center">
  <a href="assets/navi-pulse.webp"><img src="assets/navi-pulse.webp" width="23%" align="middle" alt="Pulse, in blue armor"></a>
  <a href="assets/navi-vex.webp"><img src="assets/navi-vex.webp" width="23%" align="middle" alt="Vex, in a red cape"></a>
  <a href="assets/navi-volt.webp"><img src="assets/navi-volt.webp" width="23%" align="middle" alt="Volt, in gold and white armor"></a>
  <a href="assets/navi-glitch.webp"><img src="assets/navi-glitch.webp" width="23%" align="middle" alt="Glitch, with a pixelated purple cape"></a>
</p>

The app is available through Homebrew. I keep the app’s source private.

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

My long-haired Chihuahua, **Fred**, inspired me to turn the cats in *Mewgenics* into a pack of Chihuahuas.

**[Meet the pack](https://www.nexusmods.com/mewgenics/mods/630?tab=images)** · The puppies have folded ears, smaller paws and their own yips. Even the kibble bag got a new face.

<details>
<summary>How do you keep 95 tail mutations intact?</summary>

For a mutated tail, the mod adds a tuft of fur at the base on a separate layer. That lets the original tail move as before. I compared the layers before and after conversion for **95 tail mutations** to check that each one stayed in place.

The installer rebuilds the mod from your Steam copy. In a test under Wine, all **7,686 replacement files** matched the reference build byte for byte.

</details>

[View Chihuagenics on Nexus Mods](https://www.nexusmods.com/mewgenics/mods/630)

## Other projects

- **[Cowbrick Games](https://cowbrickgames.com/)** · I designed the backend for the daily puzzles in [Tiles](https://cowbrickgames.com/tiles#puzzles-title), including the social features and in-app purchases.
- **[Personal finance app](assets/finance-preview.png)** · I built a Flutter app on Astrada to reconcile my own card and bank activity. The screenshot uses sample data.

<details>
<summary><strong>Tools and libraries</strong></summary>

- **[Flongo Framework](https://github.com/Topazoo/Flongo-Framework#sample-app)** · Try the Flask sample app with request validation and MongoDB, or [pair it with Flutter](https://github.com/Topazoo/Flongo-Stack).
- **[Windows Event Coverage](https://github.com/Topazoo/windows-event-coverage#analyze-synthetic-examples-offline)** · Use synthetic logs to see how the collector records unreadable channels and saves its place for a retry.
- **[BiosBench Evidence](https://github.com/Topazoo/biosbench-evidence#quick-start)** · Compare saved firmware reports with the byte changes you expected.

</details>

[LinkedIn](https://www.linkedin.com/in/peter-swanson-37ba2116a/) · [Python packages](https://pypi.org/user/topazoo/) · [All repositories](https://github.com/Topazoo?tab=repositories)

<img src="assets/footer.svg" alt="" width="100%">
