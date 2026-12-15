# YoYoY · Solana pool fingerprints

[**Play Formation & Stability**](https://yoyoy.beta.ge/formation.html) · [Reproduce the timing check](formation/README.md)

**Can a persistent triangle be fragile?** At 120 seconds all 145 frames show the triangle, but only 50 survive every single shared transaction removal. Switch to 30 seconds to see it form twice. Open `yoyoy33/formation.html` locally for an offline replay. This selected example uses archived GeckoTerminal trades and 69,696 timing alignments.

[**Try HMF Lab · 48 pools**](https://yoyoy.beta.ge/lab.html) · [Watch the demo](https://youtu.be/ZgkZl61p4qM) · [Open the six-pool replay](https://yoyoy.beta.ge/demo.html) · [Live dashboard](https://yoyoy.beta.ge/) · [Telegram](https://t.me/YoYoY_HMF) · Long Tail / Analytics, Data & Media

**How much data is enough?** In HMF Lab, move the wallet threshold from 50% to 90%. Five summary counts settle 34 of 48 cases at 50% and 45 at 90%. The remaining pools need more detail. The lab uses archived Solana snapshots. Request counts are estimates for this question only. [Reproduce the experiment offline](evidence/README.md).

**What does trading volume hide?** In a two-minute sample of TENEO, 96.8% of observed USD volume came from transactions with both buys and sells in the same pool. The trades reveal the pattern. Intent remains unknown.

![A two-minute view of TENEO](shots/teneo.png)

## Run the replay

Download the repository and open **yoyoy33/demo.html** in a current browser. All data and code for the replay are embedded. No API key, wallet, installation or server required. For HTTP, run the following from the repository root and open [the replay](http://127.0.0.1:8080/demo.html).

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory yoyoy33
```

Use this local command only with a clean checkout. Never serve a production worker directory. On Linux with Python 3.9+, run `python3 check_replay.py` for a separate offline smoke test.

## Share a finding

Select a pool and click **Save insight ↓ PNG** to export its fingerprint with sample time and attribution. **Compare 57 groups** takes you to the six-pool intersections. **Test coverage** runs 11,550 threshold checks on the current selection. In the default replay, timestamps resolve 4,491 cases compared with 3,886 using coverage upper bounds alone. No signup or payment is required.

## Three things to try

1. **Window → Fixed · 2m → A.** The amber ring measures USD volume in transaction hashes containing both directions in the same pool. The denominator includes all observed trade legs within that pool and window. No assumption of equal amounts, manipulation or profit.
2. **Latest rows → B → C.** One API address appears on 266 of BEAT's 300 rows. CLAVICULAR has 292 sells across 300 rows with 295 distinct addresses. The underlying spans differ. This switch affects the fingerprint panel only.
3. **Window → Shared addresses → Exclude the common address here.** One address connects B, D, E and F. Removing it leaves two addresses shared across D, E and F. Expand **57 groups** to compare every subset of two or more pools. D, E and F share transactions pairwise, yet none spans the trio. In Explore reduce row depth to see how a definite answer becomes uncertain.

![BEAT in the latest rows view](shots/beat.png)
![Local address exclusion experiment](shots/exclude.png)
![All group sizes, with known and unresolved counts](shots/groups.png)

## How CoinGecko API is used

Data source — [GeckoTerminal by CoinGecko](https://www.geckoterminal.com/solana). The worker uses the public GeckoTerminal API v2 under `/networks/solana` by default. Set a process environment variable as shown in [.env.example](.env.example) to select CoinGecko's Demo API route under `https://api.coingecko.com/api/v3/onchain/networks/solana`. The script reads the environment directly. The alternative route requires a key and endpoint access. No key is embedded in the browser.

- `/pools/{address}/trades` supplies the latest 300 or fewer indexed trade rows. Timestamp, transaction hash, API address, direction and USD volume drive the analysis.
- `/pools` and `/new_pools` supply replacement candidates on demand. The first three live slots may rotate after inactivity or repeated gaps. A candidate must span the two-minute window and trade inside it. D–F stay fixed. The active selection is a sampling heuristic, separate from the analysis.
- The replay uses a selected archive from 13 December 2026 ending at 08:28:05 UTC. Pools were chosen after inspecting the data. This is a worked example. Neither the pool selection nor the two-minute results estimate the entire market.

## How Solana is used

A Solana transaction can touch more than one liquidity pool. YoYoY groups indexed swaps by hash and compares that structure with overlap in reported addresses. An API address may represent a router, bot or multiple users. The replay exposes historical public identifiers for auditing. Live pages replace identifiers with per-publication keyed hashes. Timing and amounts can still aid correlation.

## Holomosaic analysis

A trade row belongs to a transaction and an address. Each pool's fingerprint shows sell share, paired volume, address concentration and observed peer links. The group view compares transaction and address intersections across all 57 subsets of six pools with at least two members. No composite trading score. The separate experimental clustering model is outside this release.

The interval includes the start and excludes the end. A covered pool has records bracketing both boundaries. Under the assumption of continuous indexing, common IDs in covered pools bound what remains possible. A hash missing strictly inside a partial pool's sampled span can be ruled out at its timestamp. Addresses can recur. Tied boundary timestamps remain conservative. Gaps or inconsistent indexing can break these assumptions. Unknowns stay distinct from zero. Run the replay benchmark to inspect the 11,550 test queries. These are questions on one sample, not independent market trials.

## Optional hourly publisher

Use Linux and Python 3.9+ with the standard library. Keep the worker outside the web root. On a clean checkout run:

```sh
mkdir -p public_html/yoyoy
bash yoyoy33/check.sh
bash yoyoy33/run.sh
```

The check fetches live data without publishing. The run writes index.html and demo.html to public_html/yoyoy. Serve only that output directory. Schedule run.sh hourly with Bash. For optional Telegram posting create private yoyoy33/config.json with channel and token fields, set permissions to 600, and grant the bot permission to post. Omit the file to disable posting. A sent marker limits routine retries to one post per hour. Never commit credentials or publish runtime files.

The hourly comparison uses the previous hour's first saved sample and a 50–70 minute separation. Only matched pool identities with known link states count. No inference about intervening trades. Explore controls and saved rules are local previews. The free channel receives real hourly summaries.

## Build window

The Solana dashboard, replay, bounded overlap tests, hourly digest fingerprint views and PNG export were built for Long Tail in December 2026. The underlying Holomosaic research predates the hackathon.

Mikheil Japharidze · YoYoY

## Pool selection

Free uses a shared 12-pool hourly feed. Choose 6–12 locally. The live 12-pool set contains nine reference slots and three rotating slots. Smaller live sets keep a reference majority. At first publication six additional reference slots are seeded from the active pool list when available. Historical list entries provide a fallback. The archived replay starts at six to reproduce the original sample. The other 42 catalog entries have no archived trades. Missing records remain unknown.

Explore supports 6–48 positions. Choose pools to pin, or leave all unpinned. With partial pins the remaining sample favors pools sharing distinct reported addresses with the pinned set across the fetched rows. This is a selection heuristic. Preferences are local to the browser. Pins outside a later catalog cannot be recovered from the new sample. The preview uses public data and does not enforce subscriptions.

The overview, rings and matrix use the selected set. The graph and exhaustive 57-group lab use the first six positions. Three-pool presets and the replay benchmark also use these first six. Telegram and the hourly comparison use the server's 12-pool feed.

The default publisher fetches trades for 12 pools, plus occasional discovery requests. Controls never trigger new API calls. Positions outside the server sample are marked No sample. An operator with adequate capacity can set the optional numeric pool_limit in the private config to a value from 12 to 48. More requests extend the publication delay and may reduce overlapping coverage. Leave the default for shared hosting. The 48-slot interface does not imply 48 fresh samples.
