<picture>
  <img src="assets/card-header.webp" width="100%" alt="Peter Swanson, @Topazoo">
</picture>

I’m a staff software engineer at [Astrada](https://astrada.co) in San Francisco. I build the card integrations behind expense apps.

I was a staff engineer at **Imprint** and **Marqeta**. Before that, I was a backend developer at **Synapse**.

<details>
<summary>My work in payments</summary>

At Astrada, I help expense apps show purchases from a card you already use. I work on the enrollment SDK and 3DS verification, then on the transaction and settlement feeds from Visa, Mastercard and Amex. I also build the sandbox developers use to try the API.

<picture>
  <source media="(max-width: 600px)" srcset="assets/work-map-mobile.svg">
  <img src="assets/work-map.svg" alt="Expense and accounting apps receive transaction and settlement data for enrolled cards. A separate connection through Plaid supplies bank data." width="100%">
</picture>

At **Imprint**, I worked on credit card issuance and ledgers. At **Marqeta**, I worked on the card processing engine and led network certifications. That work included PIN encryption upgrades and fallback routing for transactions.

[Full experience on LinkedIn](https://www.linkedin.com/in/peter-swanson-37ba2116a/)

</details>

## <picture><img src="assets/topaz.webp" width="22" align="absmiddle" alt=""></picture> deckd for Stream Deck

<a href="https://topazoo.github.io/deckd/"><img src="assets/deckd-desk.webp" width="100%" alt="Open the deckd demo. An illustrated Stream Deck shows a cache hit in 2 ms and a miss via Origin in 84 ms, beside an exploded view of a key. The readings are examples."></a>

I built [deckd](https://github.com/Topazoo/deckd) so Codex and Claude Code can draw diagrams across the keys on my desk.

**[Try the demo](https://topazoo.github.io/deckd/)** · Tap **Origin** to follow a cache miss, then **Back** for the next reading.

[Install on macOS](https://github.com/Topazoo/deckd#install) · [Build your own key](https://github.com/Topazoo/deckd/blob/main/sdk/README.md)

## Personal projects

<p align="center">
  <a href="https://cowbrickgames.com/tiles#puzzles-title"><img src="https://cowbrickgames.com/assets/tiles/phone-chicken.webp" width="29%" align="middle" alt="See Chicken Coop and the other daily puzzles in Tiles"></a>
  <a href="assets/finance-preview.png"><img src="assets/finance-preview.png" width="22%" align="middle" alt="Enlarge the finance app’s card and bank ledgers with sample data"></a>
  <a href="https://github.com/Topazoo/homebrew-claudenavi#meet-your-navi"><img src="https://raw.githubusercontent.com/Topazoo/homebrew-claudenavi/main/images/widget-popout.png" width="40%" align="middle" alt="See ClaudeNavi react to a passing test run"></a>
</p>

**[Tiles](https://cowbrickgames.com/tiles#puzzles-title)** · I work on these daily puzzles with Cowbrick Games. Solve equations to fill a chicken coop, or hunt for ghosts by crossing out repeated numbers.

**[Personal finance app](assets/finance-preview.png)** · I built this Flutter app on Astrada to reconcile my card and bank activity. The preview uses sample data. The source is private.

**[ClaudeNavi](https://github.com/Topazoo/homebrew-claudenavi#meet-your-navi)** · A failed build can start a battle on my desktop. The [installer](https://github.com/Topazoo/homebrew-claudenavi#install) and [design notes](https://github.com/Topazoo/homebrew-claudenavi#how-it-works) are public. The app source is private.

## Local inference on a 12 GB GPU

I ran Flash-Next 125B on the same 30 questions with two different quantizations and multi-token prediction enabled. At **69.5 tokens/s** it got **23 right**. At **88.0 tokens/s** it got **20 right**.

<details>
<summary>Hardware, all four runs and how I scored them</summary>

<picture>
  <source media="(max-width: 600px)" srcset="assets/inference-performance-mobile.svg">
  <img src="assets/inference-performance.svg" alt="RTX 4070 SUPER with 12 GB VRAM, 64 GB system RAM, Intel i9-14900K and NVMe storage. All generation rates follow in the table." width="100%">
</picture>

[Strata](https://github.com/Niko1221/Strata) on my machine · November 20, 2026

| Configuration | Tokens/s | Correct |
| --- | ---: | ---: |
| Flash-Next 125B · IQ3_XXS | 53.2 | 22/30 |
| Flash-Next 125B · IQ3_XXS + MTP | 69.5 | 23/30 |
| Flash-Next 125B · IQ2_XS + MTP | 88.0 | 20/30 |
| DeepSeek-V4.1 · 2-bit, 5 of 6 experts | 15.9 | 26/30 |

I scored one final answer per question. My set has six questions each on code tracing, logic, math, counting and step-by-step procedures. These are pooled generation rates, excluding prompt processing and tool execution. The MTP runs used a draft model and a 32K context window.

</details>

<details>
<summary>My coding setup and the Rust cache experiment</summary>

I use Claude Code with a local Groot-19B-A3B worker on a custom [llama.cpp](https://github.com/ggml-org/llama.cpp) build. On October 29 it generated **103 tokens/s** across 181 mixed chat and test requests with IQ4_XS weights, 128K context, a Q8 key/value cache and n-gram speculative decoding. That workload was separate from the 30 questions above.

I wrote a Rust cache-eviction library with a C interface for Strata’s expert store. With a 37 GB cache, combining recency and frequency reduced simulated SSD miss bytes by **16–18%** against LRU on a second, unseen trace. The replay measured bytes, so the effect on generation speed is still an open question.

</details>

## Tools and libraries

- **[Flongo Framework](https://github.com/Topazoo/Flongo-Framework#sample-app)** · Try the Flask sample app with request validation and MongoDB, or [pair it with Flutter](https://github.com/Topazoo/Flongo-Stack).
- **[Windows Event Coverage](https://github.com/Topazoo/windows-event-coverage#analyze-synthetic-examples-offline)** · Use synthetic logs to see how the collector records unreadable channels and saves its place for a retry.
- **[BiosBench Evidence](https://github.com/Topazoo/biosbench-evidence#quick-start)** · Compare saved firmware reports with the byte changes you expected.

[LinkedIn](https://www.linkedin.com/in/peter-swanson-37ba2116a/) · [Python packages](https://pypi.org/user/topazoo/) · [All repositories](https://github.com/Topazoo?tab=repositories)

<img src="assets/footer.svg" alt="" width="100%">
