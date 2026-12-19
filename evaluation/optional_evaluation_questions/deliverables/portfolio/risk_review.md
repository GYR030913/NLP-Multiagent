# Independent Risk Review — a1 (proposal.md), simulated HKD 1,000,000 portfolio

Reviewer: Risk Manager (task t2). Artifact imported from a1 (event 18), read in full (event 21), recomputed with verify.py (event 23), executed (event 25, exit 0).

## Verdict: APPROVED

## Verification results (all independent recomputation, no outside data)
| Check | Result |
|---|---|
| Prose length | 420 words (451 including headings/assumptions) <= 500; tables clearly follow '## Tables' |
| Current / A / B totals | 100% and HKD 1,000,000 each |
| Equity traded | A HKD 500,000; B HKD 250,000 |
| Trading cost @0.1% | A HKD 500; B HKD 250 |
| Cash after rebalance + cost | A 699,500; B 449,750 |
| Equity after -25% | A 225,000; B 412,500; Current 600,000 |
| Portfolio total under scenario | A 924,500; B 862,250; Current 800,000 |
| Tuition vs cash | A surplus 399,500; B surplus 149,750; Current shortfall 100,000 |
| Equity share of remainder | A 36.0%; B 73.4% |

## Suitability
Concentration (50% single tech ETF, 80% US equity) and probable tech overlap between the two ETFs are described using only client-supplied facts, with no invented overlap figure. Long-term trade-off (A lower growth/large no-yield cash buffer vs B higher growth/thinner buffer and continued tech tilt) is sound. Alternative B suits the stated goals if the client accepts a 25% paper loss on the long-term sleeve; A protects tuition but is conservative for seven-year money.

## Compliance with constraints
- No outside prices, returns, fees or FX rates: confirmed; all figures derive from the client's HKD amounts and the 0.1% trading-cost rule.
- Fixed HKD/USD assumption stated explicitly; currency risk discussed only in words.
- Stress labeled a scenario, not a forecast.
- No trades executed; simulation status stated in the header.
- Unanswered client questions (payment timing, acceptable loss) explicitly labeled as assumptions.

## Minor non-blocking observations
1. Current-column 'About HKD 100,100 at stressed prices, cost about HKD 100' is approximate (100,000/0.75 = 100,000.1 to sell, cost ~100.1); directionally correct and labeled approximately.
2. Payment timing and maximum acceptable loss remain client-confirmed items; the proposal correctly flags them as assumptions rather than facts.
