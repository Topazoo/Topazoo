<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/card-header-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-header.webp">
  <img src="assets/card-header.webp" width="100%" alt="Peter Swanson, @Topazoo">
</picture>

I’m a staff software engineer at [Astrada](https://astrada.co) in San Francisco. I build the SDK and transaction feeds that connect the cards in your wallet to your expense app.

I was a backend developer at **Synapse** from 2019 to 2021, then worked on card processing at **Marqeta** and the credit card ledger at **Imprint**.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="assets/payments-mobile-light.webp">
  <source media="(max-width: 600px)" srcset="assets/payments-mobile.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/payments-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/payments.webp">
  <img src="assets/payments.webp" width="100%" alt="At Marqeta (2021–2024), I advanced from Software Engineer II to Senior Software Engineer to Staff Engineer. A $50 authorization clears for $60 after a tip. Imprint, Staff Engineer (2024–2025). A $20 payment leaves $40. At a sample daily rate of 0.075%, one day of interest is $0.03. Astrada, Staff Engineer (2025–present). An expense app codes the $60 dinner to 6100 · Meals.">
</picture>

<details>
<summary><strong>My work in payments</strong> · From a $50 authorization to a $60 expense</summary>

**Marqeta** · Software Engineer II (2021) → Senior Software Engineer (2022) → **Staff Engineer** (2024)

A &#36;10 tip means the processor has to match the [&#36;60 final charge to the original &#36;50 authorization](https://www.marqeta.com/docs/developer-guides/gateway-jit-funding-scenarios). I worked on the processing engine and led network certifications, including PIN encryption upgrades and fallback routing.

**Imprint** · I worked on card issuance and the [credit card ledger](https://tech.imprint.co/how-imprint-build-card-issuing-platform/), including deferred-interest programs. The notebook shows one day of interest on a &#36;40 balance at a sample daily rate of 0.075%. With a financed purchase on the same statement, the ledger also tracks which balance each payment reduces.

**Astrada** · The expense app sees [one transaction](https://docs.astrada.co/docs/transaction) settle for &#36;60 and assigns it to **6100 · Meals**, a sample expense account. I work on card enrollment, 3DS verification and transaction feeds from Visa, Mastercard and Amex. I also build [sandbox tools](https://docs.astrada.co/docs/sandbox-card-enrollment) for developers and work on bank linking through Plaid.

</details>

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

I built [deckd](https://github.com/Topazoo/deckd) so Codex and Claude Code can draw diagrams across the keys on my desk.

**[Try the demo](https://topazoo.github.io/deckd/)** · Tap **Origin** to follow a cache miss, then **Back** for the next reading.

[Install on macOS](https://github.com/Topazoo/deckd#install) · [Build your own key](https://github.com/Topazoo/deckd/blob/main/sdk/README.md)

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> ClaudeNavi

<p align="center">
  <a href="assets/navi-pulse.webp"><img src="assets/navi-pulse.webp" width="23%" align="middle" alt="Pulse, in blue armor"></a>
  <a href="assets/navi-vex.webp"><img src="assets/navi-vex.webp" width="23%" align="middle" alt="Vex, in a red cape"></a>
  <a href="assets/navi-volt.webp"><img src="assets/navi-volt.webp" width="23%" align="middle" alt="Volt, in gold and white armor"></a>
  <a href="assets/navi-glitch.webp"><img src="assets/navi-glitch.webp" width="23%" align="middle" alt="Glitch, with a pixelated purple cape"></a>
</p>

I built [ClaudeNavi](https://github.com/Topazoo/homebrew-claudenavi), a desktop companion that tracks up to **five Claude Code and Codex CLI sessions**. I can see which project needs permission and what tool ran last without flipping between terminals.

Each Navi has a voice of its own. Chat with Vex about a test run, switch to Pulse and your memories and level carry over. A streak of errors can start a battle. Get the tests green again and you can earn one of **25 Battle Chips**.

**[Install](https://github.com/Topazoo/homebrew-claudenavi#install)** · [Meet all eight Navis](https://github.com/Topazoo/homebrew-claudenavi#meet-your-navi) · [How it works](https://github.com/Topazoo/homebrew-claudenavi#how-it-works)

<details>
<summary>See the Agents tab and a battle in action</summary>

In this demo, [Pulse](assets/navi-agents.jpg) shows Codex waiting for permission to push while Claude runs tests in another project. In the battle view, Vex lands a three-hit combo against Phantom.

<p align="center">
  <a href="assets/navi-agents.jpg"><img src="assets/navi-sessions.jpg" width="326" align="middle" alt="Enlarge Pulse’s widget with five sample coding sessions. The API project is waiting for permission to push."></a>
  <a href="assets/navi-phantom.webp"><img src="assets/navi-phantom.webp" width="346" align="middle" alt="Enlarge the scene where Vex lands a three-hit combo against Phantom"></a>
</p>

**How the dialogue stays responsive** · A local daemon sends a line in the character’s voice straight to the Tauri widget. A language model writes a more specific reply in the background. If it passes the dialogue checks, it replaces the first line. SQLite keeps the memories between sessions.

The Homebrew formula and release binaries are public. The application source is private.

</details>

## Other projects

- **[Cowbrick Games](https://cowbrickgames.com/)** · I designed the backend for daily games, social features and in-app purchases. [Explore the puzzles in Tiles](https://cowbrickgames.com/tiles#puzzles-title).
- **[Personal finance app](assets/finance-preview.png)** · My Flutter app uses Astrada to reconcile card and bank activity. The preview uses sample data.

## Tools and libraries

- **[Flongo Framework](https://github.com/Topazoo/Flongo-Framework#sample-app)** · Try the Flask sample app with request validation and MongoDB, or [pair it with Flutter](https://github.com/Topazoo/Flongo-Stack).
- **[Windows Event Coverage](https://github.com/Topazoo/windows-event-coverage#analyze-synthetic-examples-offline)** · Use synthetic logs to see how the collector records unreadable channels and saves its place for a retry.
- **[BiosBench Evidence](https://github.com/Topazoo/biosbench-evidence#quick-start)** · Compare saved firmware reports with the byte changes you expected.

[LinkedIn](https://www.linkedin.com/in/peter-swanson-37ba2116a/) · [Python packages](https://pypi.org/user/topazoo/) · [All repositories](https://github.com/Topazoo?tab=repositories)

<img src="assets/footer.svg" alt="" width="100%">
