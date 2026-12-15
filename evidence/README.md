# YoYoY · Evidence lab
Open YoYoY-Lab.html locally. Run python3 check.py to regenerate it and print tests. Both original source archives are included. Python 3.9+, offline.

For one pool in one window let b,s be buy and sell counts, x,y distinct buyers and sellers, u distinct wallets, d=x+y-u. Assume one counted wallet and direction per trade and consistent units across counters. A wallet is an indexed address and may route other users' trades.

For the largest individual count the exact lower bound is max(ceil((b+s)/u),ceil((b+d)/x),ceil((s+d)/y),2 if d>0 else 1), omitting zero denominators. Each overlapping wallet needs one trade on each side. For sufficiency at cap M assign those mandatory trades and one to every other wallet. Fill each side's exclusive wallets first. Shared wallets must then fit max(d,b-(x-d)M)+max(d,s-(y-d)M) trades, which is at most dM by the four inequalities. If d=0 each side is independent. The maximum puts all spare trades on one shared wallet, b+s-x-y+2, or max(b-x+1,s-y+1) when disjoint. An intermediate threshold needs detail. The two allocations need not be observed to prove ambiguity.

Exhaustive test through nine rows. Pilot checks use nonoverlapping, bracketed, nonempty 120s windows starting one second after each pool's oldest sampled time. Counters reconstructed from the same records test the logic, not API consistency. The separate 90-pool screen uses actual m5 counters from five sequential pages, first appearance per pool. No matched raw trades for that screen. An indeterminate pool can remain so after one detail call. No live billing estimate for the full dashboard. No assumption that transaction links, USD volume or unrelated alerts can use these savings.

https://status.coingecko.com/info_notices/416367
https://coingecko-api-v3.readme.io/reference/pools-addresses
