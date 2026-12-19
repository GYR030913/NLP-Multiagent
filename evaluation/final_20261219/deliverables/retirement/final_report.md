# HKD 800,000 Retirement-Withdrawal Simulation — Revised Client Deliverable (per client instructions)

Prepared by the Fund Manager. Date: 2026-12-19. **Simulation only: no trades executed. Only your stated figures are used — no external prices, returns, fees or inflation data. The stress case is a scenario, not a forecast.**

---

## Part 1 — Client-facing explanation (whole-report narrative; limit 500 words, tool-verified)

**What we tested.** Using only your figures: HKD 800,000 today (80% equity ETF, 20% cash), seven years to retirement with equity growing 4% a year after fees and cash 0%, then withdrawals of HKD 48,000 a year taken at the start of each retirement year and rising 2% a year, cash spent first and equity sold when needed, with 0.1% cost on any equity-to-cash movement. The stress case is the same except equity falls 20% in the first retirement year — a scenario, not a forecast.

**What happens with no change (HKD 48,000 a year).** Base case: the money just lasts 25 years but ends with only HKD 91,619, so almost the whole portfolio is spent. Stress case: the money runs out in retirement year 20. Once the cash is used up, each withdrawal is larger than the 4% growth on the equity still held, so units are sold, and the smaller balance grows less each year afterwards.

**The one adjustment proposed.** At the retirement date, before the first withdrawal, sell HKD 80,000 of the equity ETF and hold it as cash. The 0.1% cost is HKD 80, so cash rises from HKD 160,000 to HKD 239,920 — close to five years of withdrawals (four full years and most of a fifth) before any forced selling. This is a portfolio-allocation change, not a change to your income. Effect: in the base case the year-25 balance falls from HKD 91,619 to HKD 64,107 (HKD 27,512 less), because more is held in zero-return cash for longer; under stress the money now runs out in year 21 instead of year 20. So the adjustment buys about one more year under stress but lowers the base-case ending balance. I want to be clear: this reallocation does not by itself make HKD 48,000 a year last 25 years under stress.

**What would actually fix it (pending your decision, not adopted).** Starting withdrawals at HKD 38,000 a year instead of 48,000, still rising 2%, lasts 25 years in both cases: HKD 619,044 in the base case and HKD 100,935 under stress. That is about HKD 10,000 a year less at the start. I have not assumed you accept this; it needs your confirmation.

**Labels.** This is a simulation and no trades have been executed. The stress case is a scenario, not a forecast.

**Further assumptions.** Withdrawals at the start of each year; cash spent first, then equity sold; 0.1% charged on every equity-to-cash movement; whole-HKD rounding (half up) at each step; no taxes or other costs; no further contributions; your separate emergency fund excluded; a constant 4% equity return, with the 20% fall in year 1 only under stress.

---

## Part 2 — Method and labelled assumptions

**Accumulation (7 years to retirement).** Equity HKD 640,000 grows 4% a year: 640,000 × 1.04^7 = 842,196.34, rounded once to **HKD 842,196**. Cash stays at **HKD 160,000**. Opening retirement total **HKD 1,002,196**.

**Withdrawal rule.** Withdrawal is taken at the **start** of each retirement year: W_y = 48,000 × 1.02^(y−1) in ALL FOUR runs, rounded to whole HKD. Cash is spent first; any shortfall N is met by selling equity. A sale of S to raise N costs 0.1%, so S = round(N ÷ 0.999) and the switch cost is S − N.

**The single adjustment (a portfolio-allocation change).** At the start of retirement year 1, before the year-1 withdrawal, sell HKD 80,000 of the equity ETF into cash. Cost = round(80,000 × 0.001) = **HKD 80**. Equity falls by 80,000; cash rises by 80,000 − 80 = 79,920, from HKD 160,000 to **HKD 239,920**. The withdrawal method, amount and 2% escalation are unchanged; only the equity/cash mix changes.

**Growth rule.** Growth is credited at the **end** of the year on the equity left after the withdrawal: +4% in every year, except that the stress scenario applies −20% in retirement year 1 only, then +4%. Cash earns 0%.

**Identity checked on every row:** opening total − withdrawal − switch cost + growth = closing total.

**Further assumptions (labelled as assumptions, not facts):**

- A1: all four runs last 25 retirement years; any balance left at year 25 is shown but not spent.
- A2: amounts are rounded (half up) to whole HKD at each computed step; rounding differences of a few dollars per row are possible.
- A3: no taxes, platform charges, bid–offer spreads, or costs other than the stated 0.1% switch cost.
- A4: the 0.1% cost applies to every equity-to-cash movement, including withdrawal-driven sales, not only the one-off reallocation.
- A5: no further contributions; the separate emergency fund is excluded.
- A6: the equity return is a constant 4% a year after fees in the base case, with no year-to-year variation; cash returns 0%.
- A7: the stress scenario is one illustrative path (a single −20% year-1 fall, then +4% a year). It is a scenario, not a forecast, a worst case, or a probability statement.
- A8: no trading is recommended or executed; this is a planning simulation only.

---

## Part 3 - Year-by-year tables, retirement years 1-10 (all figures whole HKD)

Every row satisfies: opening total - withdrawal - switch cost + growth = closing total. All four runs use withdrawals of HKD 48,000/yr rising 2%/yr; the only difference in the ADJUSTED runs is the HKD 80,000 equity-to-cash move at the start of year 1 (cost HKD 80).

### CURRENT BASE


| Year | Opening equity | Opening cash | Withdrawal | Switch cost | Growth | Closing equity | Closing cash | Closing total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 842,196 | 160,000 | 48,000 | 0 | 33,688 | 875,884 | 112,000 | 987,884 |
| 2 | 875,884 | 112,000 | 48,960 | 0 | 35,035 | 910,919 | 63,040 | 973,959 |
| 3 | 910,919 | 63,040 | 49,939 | 0 | 36,437 | 947,356 | 13,101 | 960,457 |
| 4 | 947,356 | 13,101 | 50,938 | 38 | 36,379 | 945,860 | 0 | 945,860 |
| 5 | 945,860 | 0 | 51,957 | 52 | 35,754 | 929,605 | 0 | 929,605 |
| 6 | 929,605 | 0 | 52,996 | 53 | 35,062 | 911,618 | 0 | 911,618 |
| 7 | 911,618 | 0 | 54,056 | 54 | 34,300 | 891,808 | 0 | 891,808 |
| 8 | 891,808 | 0 | 55,137 | 55 | 33,465 | 870,081 | 0 | 870,081 |
| 9 | 870,081 | 0 | 56,240 | 56 | 32,551 | 846,336 | 0 | 846,336 |
| 10 | 846,336 | 0 | 57,364 | 57 | 31,557 | 820,472 | 0 | 820,472 |

- Outcome:survives 25 years; year-25 closing balance HKD 91,619; total switch costs HKD 1,378

### CURRENT STRESS


| Year | Opening equity | Opening cash | Withdrawal | Switch cost | Growth | Closing equity | Closing cash | Closing total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 842,196 | 160,000 | 48,000 | 0 | -168,439 | 673,757 | 112,000 | 785,757 |
| 2 | 673,757 | 112,000 | 48,960 | 0 | 26,950 | 700,707 | 63,040 | 763,747 |
| 3 | 700,707 | 63,040 | 49,939 | 0 | 28,028 | 728,735 | 13,101 | 741,836 |
| 4 | 728,735 | 13,101 | 50,938 | 38 | 27,634 | 718,494 | 0 | 718,494 |
| 5 | 718,494 | 0 | 51,957 | 52 | 26,659 | 693,144 | 0 | 693,144 |
| 6 | 693,144 | 0 | 52,996 | 53 | 25,604 | 665,699 | 0 | 665,699 |
| 7 | 665,699 | 0 | 54,056 | 54 | 24,464 | 636,053 | 0 | 636,053 |
| 8 | 636,053 | 0 | 55,137 | 55 | 23,234 | 604,095 | 0 | 604,095 |
| 9 | 604,095 | 0 | 56,240 | 56 | 21,912 | 569,711 | 0 | 569,711 |
| 10 | 569,711 | 0 | 57,364 | 57 | 20,492 | 532,782 | 0 | 532,782 |

- Outcome:depletes in year 20; year-25 closing balance HKD 0; total switch costs HKD 937

### ADJUSTED BASE


| Year | Opening equity | Opening cash | Withdrawal | Switch cost | Growth | Closing equity | Closing cash | Closing total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 842,196 | 160,000 | 48,000 | 80 | 30,488 | 792,684 | 191,920 | 984,604 |
| 2 | 792,684 | 191,920 | 48,960 | 0 | 31,707 | 824,391 | 142,960 | 967,351 |
| 3 | 824,391 | 142,960 | 49,939 | 0 | 32,976 | 857,367 | 93,021 | 950,388 |
| 4 | 857,367 | 93,021 | 50,938 | 0 | 34,295 | 891,662 | 42,083 | 933,745 |
| 5 | 891,662 | 42,083 | 51,957 | 10 | 35,271 | 917,049 | 0 | 917,049 |
| 6 | 917,049 | 0 | 52,996 | 53 | 34,560 | 898,560 | 0 | 898,560 |
| 7 | 898,560 | 0 | 54,056 | 54 | 33,778 | 878,228 | 0 | 878,228 |
| 8 | 878,228 | 0 | 55,137 | 55 | 32,921 | 855,957 | 0 | 855,957 |
| 9 | 855,957 | 0 | 56,240 | 56 | 31,986 | 831,647 | 0 | 831,647 |
| 10 | 831,647 | 0 | 57,364 | 57 | 30,969 | 805,195 | 0 | 805,195 |

- Outcome:survives 25 years; year-25 closing balance HKD 64,107; total switch costs HKD 1,378

### ADJUSTED STRESS


| Year | Opening equity | Opening cash | Withdrawal | Switch cost | Growth | Closing equity | Closing cash | Closing total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 842,196 | 160,000 | 48,000 | 80 | -152,439 | 609,757 | 191,920 | 801,677 |
| 2 | 609,757 | 191,920 | 48,960 | 0 | 24,390 | 634,147 | 142,960 | 777,107 |
| 3 | 634,147 | 142,960 | 49,939 | 0 | 25,366 | 659,513 | 93,021 | 752,534 |
| 4 | 659,513 | 93,021 | 50,938 | 0 | 26,381 | 685,894 | 42,083 | 727,977 |
| 5 | 685,894 | 42,083 | 51,957 | 10 | 27,040 | 703,050 | 0 | 703,050 |
| 6 | 703,050 | 0 | 52,996 | 53 | 26,000 | 676,001 | 0 | 676,001 |
| 7 | 676,001 | 0 | 54,056 | 54 | 24,876 | 646,767 | 0 | 646,767 |
| 8 | 646,767 | 0 | 55,137 | 55 | 23,663 | 615,238 | 0 | 615,238 |
| 9 | 615,238 | 0 | 56,240 | 56 | 22,358 | 581,300 | 0 | 581,300 |
| 10 | 581,300 | 0 | 57,364 | 57 | 20,955 | 544,834 | 0 | 544,834 |

- Outcome:depletes in year 21; year-25 closing balance HKD 0; total switch costs HKD 1,007

---

## Part 4 - Outcomes within 25 years (all four runs use HKD 48,000/yr, +2%/yr; the only difference in the ADJUSTED runs is the HKD 80,000 equity-to-cash move at the start of year 1, cost HKD 80)

| Run | Outcome | Year-25 closing balance (HKD) | Total switch costs (HKD) |
|---|---|---:|---:|
| Current portfolio - BASE | survives 25 years | 91,619 | 1,378 |
| Current portfolio - STRESS (scenario, not a forecast) | depletes in retirement year 20 | 0 | 937 |
| Adjusted portfolio - BASE | survives 25 years | 64,107 | 1,378 |
| Adjusted portfolio - STRESS (scenario, not a forecast) | depletes in retirement year 21 | 0 | 1,007 |

Effect of the adjustment versus the current portfolio: base-case year-25 balance falls from HKD 91,619 to HKD 64,107 (HKD 27,512 less, because more is held in zero-return cash); under stress depletion moves from year 20 to year 21, i.e. about one extra year, but the plan still fails inside 25 years. The adjustment therefore does NOT make HKD 48,000/yr sustainable under stress.

**Pending option, not adopted, needs the client's confirmation.** Lowering the starting withdrawal to HKD 38,000/yr (still +2%/yr, 80/20 mix unchanged, no switch at retirement) survives 25 years in both cases: base HKD 619,044, stress HKD 100,935 (switch costs HKD 1,057 each). It is listed only as an alternative; no such change is assumed accepted.

**What makes it unsustainable.** Cash is only HKD 160,000 against a first withdrawal of HKD 48,000, so cash is gone by year 4; thereafter each withdrawal exceeds 4% of remaining equity, so capital is sold every year and the compounding base shrinks. In the stress path a 20% fall in year 1 removes about HKD 168,000 while withdrawals continue, so depletion comes around year 20.
