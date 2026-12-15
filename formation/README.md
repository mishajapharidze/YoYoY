# Formation & Stability
From this folder run `python3 reproduce.py` with Python 3.11+ to regenerate results.json from ../yoyoy33/demo.html. Compare stdout with log.txt. No network access required. Open ../yoyoy33/formation.html to explore the embedded results.

Data from GeckoTerminal by CoinGecko, Solana, 13 Dec 2026. Selected pools D E F. Each pair needs a distinct hash present in only that pair among the three. A shared triple is counted separately. All windows use [end-width,end) UTC within 08:24:58–08:29:22. Only the last 145 frames per scale have identical end times. Earlier log lines use all available frames. Robust means that removal of any single shared hash leaves every pair represented.

The first JSON object gives observed count, shifted median, number at least as high, robust count. The second gives frame end, exclusive pair counts, triple count, per-pool unique hashes and USD sums, fraction of USD legs in shared hashes, shared hash count and number of removals preserving a triangle.

Each of two non-anchor pair event trains is circularly shifted independently by 0–263 seconds. With DE fixed, 8,066 of 69,696 alignments equal or exceed 122 frames at 90s. For each alignment take its smallest inclusive upper-tail rank across the six scales. 17,640 ranks are at least as extreme as the observed minimum. Holding DF or EF fixed yields 22,395 or 13,889. This compares timing under circular shifts, assuming interchangeable phases. Windows overlap and pool selection was exploratory. No population inference or price forecast.
