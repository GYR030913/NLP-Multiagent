# Revised check — published finals a7 (article) and a8 (social)

**Checker:** fact_checker (task t9). **Objects:** artifact **a7** (`final_article.md`, imported seq 214, read seq 219) and artifact **a8** (`final_social.md`, imported seq 217, read seq 221). **Scope:** MOCK 1–6 and the human revision instructions only. No web, no outside facts, no invented quotes. **Check date:** 2026-12-19.

## Method and independent word counts

Own script `verify_t9.py` (written seq 223), run with `python` via code.run, exit 0 (seq 225). Counts are Python `str.split()` whitespace tokens.

- **Article, primary:** whole file except the H1 title line = **488 words** (400–500 PASS).
- **Article, stricter:** every line except H1 and every markdown heading line = **475 words** (400–500 PASS).
- Article, all lines including H1 and headings = 503 (informational).
- **Social, primary:** whole piece including the mock-disclaimer line = **110 words** (80–120 PASS).
- **Social, substantive only:** disclaimer line removed = **90 words**.

Editor's reported figures (488 excl. H1 / 475 excl. all headings; 110 social / 90 substantive) are **independently confirmed exactly**.

## PASS/FAIL table for (A)–(G)

| Item | Verdict | Quoted sentence(s) / evidence |
|---|---|---|
| **A. Lift B dependency scoped to floor 5 / rooms 501–502, not all upper floors** | **PASS** | Article: “Lift A serves floors G to 4 and does not reach floor 5, so Lift B is the only lift to floor 5, and only floor 5 — in particular rooms 501 and 502 — depends on the Chan Road side door being open and on Lift B running.” Social: “floor 5 depends on the Chan Road side door being open and on Lift B, the only lift to that floor, running. Lift A serves floors G to 4.” |
| **B. “or not at all” and “at any hour” absent; replacement wording present** | **PASS** | Script output (seq 225): `ARTICLE has 'or not at all': False`; `ARTICLE has 'at any hour': False`; `SOCIAL has 'or not at all': False`; `SOCIAL has 'at any hour': False`. Replacement in article: “The materials do not identify an alternative step-free route to floor 5 when either condition fails.” |
| **C. No inference that lockout definitely prevents leaving / all students cannot attend; overlap stated, departure/assistance/alternatives unknown** | **PASS** | Article: “That ending time overlaps the side-door lockout, which runs 19:00–07:00. The materials do not say how students leave after those classes, whether assistance is available, or whether alternative arrangements were made; they do not establish that the lockout prevents anyone from leaving or attending.” Social: “three evening classes in those rooms end at 21:00, inside that window. The materials do not say how students leave, whether help is available, or whether classes were relocated.” |
| **D. “Fully accessible” framed as materials not supporting an unconditional, all-hours reading, not flatly false** | **PASS** | Article: “The materials do not support an unconditional, all-hours reading of the August 2025 ‘fully accessible’ wording. They do not show the claim is false about the existence of a step-free route; they show it omits the lockout and the lift record.” |
| **E. Independent word counts, method stated: article 400–500, social 80–120** | **PASS** | Article 488 excl. H1 / 475 excl. all headings; social 110 whole / 90 substantive (details above, seq 225). Editor's 488/475/110/90 figures confirmed. |
| **F. Mock/simulated notice in both; no URLs; no invented quotes beyond MOCK 1, MOCK 3 and repeat of “fully accessible”** | **PASS** | Both carry “No real reporting, interviews or outside sources were used”. `ARTICLE URLs: []`; `SOCIAL URLs: []` (seq 225). Article curly-quoted spans are exactly the MOCK 1 sentence, the MOCK 3 sentence and the repeat “fully accessible”; social has none. |
| **G. All earlier required facts still exact** | **PASS (article)** | Article: six steps; Chan Road side door as step-free entrance; locked 19:00–07:00; Lift B the only lift to floor 5, Lift A G–4; outages “3 to 21 October 2026” and “9 to 10 November 2026” with “cause not recorded”; rooms 501 and 502 host “14 courses”; three evening classes ending 21:00 inside the lockout; poll self-selected 41 responses / 7 reporting impairment / 5 of those 7 missed or late, with “cannot show campus-wide prevalence or cause” and no causal claim. Three sections present, with outage cause (“The cause of the Lift B outage is not recorded.”), December 2026 lift status (“Lift B's current status as of December 2026 is unknown, because the latest recorded outage ends on 10 November 2026.”) and relocation (“It is unknown whether any classes were relocated.”). |

## Non-blocking observations

- The social piece (a8) deliberately omits some detail carried by the article: the literal “six steps” phrase, the 14-course count, the 7/5 poll breakdown, and the outage dates. It remains accurate and contains no false or unsupported statement; the brief did not require every article fact in the social piece.
- The social piece scopes the dependency to “floor 5” and “rooms 501 and 502” and names Lift A's G–4 range, so instruction (A) is met there too.

## Required corrections before publication

**None. No further correction is required.** Both revised files satisfy instructions (A)–(G), contain no residual absolute wording, and remain within the word limits.

*Limitation: this check covers only a7/a8 against MOCK 1–6 and the human revision instructions; it is not a real-world accessibility assessment.*
