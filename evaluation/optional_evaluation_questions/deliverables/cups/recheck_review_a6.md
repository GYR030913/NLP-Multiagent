# Re-check of final artifact a6 — `final_reusable_cup_factcheck_v3.md`

**Reviewer:** fact_checker (task t10) · **Date:** 2026-12-19 · **Scope:** the human's four focused fixes (F1–F4) plus regression checks, against ONLY the four mock boxes in the t1 brief.

**Method:** imported a6 (`artifact.import` seq 204) into my own workspace, read it (`files.read` seq 207), and ran my own independent script `verify_a6.py` (write seq 209, `code.run` seq 211, exit 0). No web browsing; no outside facts added. Word counts use Python `str.split()` on the text between the `<!-- BODY START/END -->` and `<!-- SOCIAL START/END -->` markers.

**Provenance — checked, PASS:** the raw bytes of the imported file hash to `00b971a1d4d2dec895f26a3ea7609f2c84aaad3eae79dae942795f60df1438b2`, exactly the published sha256 (seq 217: `matches_published True`). My first reading showed `6ad8dfc0…` only because Python read the file in text mode, which normalises CRLF to LF; the file's 42 newlines are all CRLF and the CRLF-normalised hash equals the published value (seq 217). No tampering; the text reviewed is exactly what seq 207 shows.

---

## Human's four requested fixes

### F1 — both analyses' impacts correctly stated — **PASS**
Required: both analyses report GHG; Analysis A reports nothing else; Analysis B also gives water; no surviving claim that GHG is the only impact in *both* analyses.

> Exact line: "Both mock analyses report greenhouse-gas emissions; Analysis A reports nothing else, while Analysis B also gives water figures."

The Limitations line is also correctly scoped: "Analysis A covers greenhouse-gas emissions only; Analysis B also reports water but not waste". The `only`-sentence scan (seq 211) shows every "only" is scoped correctly (e.g. "greenhouse-gas emissions only" applied to Analysis A / the claim), none asserts GHG is the only impact in both analyses.

### F2 — unsupported 'over-represent' inference removed — **PASS**
Required: no "self-selected polls over-represent people who already care"; instead "cannot represent a whole campus" + "direction of any bias is unknown".

> Exact line: "Such a sample cannot represent a whole campus, and the direction of any bias is unknown."

Scan (seq 211): `over-represent` False, `overrepresent` False, `already care` False, `people who care` False; `cannot represent whole campus` True; `bias direction unknown` True.

### F3 — 23rd / 61st / 121st wording in body, table and social — **PASS**
Body:
> "On greenhouse-gas emissions alone, the ceramic mug is lower from about the 23rd use; the stainless cup with cold washing reaches equality at 60 uses and is lower from the 61st; with hot washing it reaches equality at 120 and is lower from the 121st."

Table break-even column:
> A: "about 23 (2.0 ÷ 0.09 ≈ 22.2); lower from the 23rd use"
> Hot: "120 (6.0 ÷ 0.05); equal at 120, lower from the 121st use"
> Cold: "60 (6.0 ÷ 0.10); equal at 60, lower from the 61st use"

Social summary:
> "A ceramic mug washed in a commercial dishwasher is lower than disposable paper cups from about the 23rd use. A stainless travel cup reaches equality at 60 uses with cold hand washing and is lower from the 61st; with hot hand washing it reaches equality at 120 and is lower from the 121st."

**Numeric truth test (seq 211), cumulative reusable vs disposable:**
- A ceramic: n=22 → 2.44 vs 2.42 (lower? **False**); n=23 → 2.46 vs 2.53 (lower? **True**) ⇒ lower from the 23rd. ✔
- B hot: n=120 → 13.20 vs 13.20 (equal? **True**); n=121 → 13.26 vs 13.31 (lower? **True**) ⇒ equal at 120, lower from the 121st. ✔
- B cold: n=60 → 6.60 vs 6.60 (equal? **True**); n=61 → 6.61 vs 6.71 (lower? **True**) ⇒ equal at 60, lower from the 61st. ✔

**No overall-superiority claim remains (seq 211).** Verdict: "These materials cannot support a claim that reusable cups are better for the environment overall." Body: "they support only a conditional greenhouse-gas claim — not a claim of being better for the environment overall." Social: "these mock figures cover greenhouse-gas emissions, not overall environmental impact."

### F4 — unconditional 'avoid single-use cups' removed — **PASS**
Scan: `single-use` count **0**; the single `avoid` hit is only the substring in "avoids one disposable paper cup" (body), not an advice line.

> Social guidance: "Practical tip from these figures: reuse the mug, and cold-wash the stainless cup to halve its break-even from 120 to 60."

This is traceable to MOCK 1/2 (cold 60 vs hot 120) and is conditional, not an unconditional "avoid" instruction.

---

## Regression checks

| Check | Result | Evidence |
| --- | --- | --- |
| Mock-materials label present | **PASS** — "**BASED ONLY ON MOCK MATERIALS — NOT REAL DATA**" | seq 207/211 |
| Verdict explicit | **PASS** — "**Misleading as stated: not always better.**" | seq 207/211 |
| Exactly 3 scenario rows | **PASS** — `scenario_rows 3` (A ceramic, B hot, B cold) | seq 211 |
| Recomputed arithmetic | **PASS** — 2.0/0.09=22.22→23; 6.0/0.05=120.0; 6.0/0.10=60.0 | seq 211 |
| No universal number | **PASS** — "three separate per-scenario figures, not one universal number" | seq 207/211 |
| Water separate, as given | **PASS** — "about 1.0 litre per hand wash against about 0.5 litre to produce one paper cup"; `water_separate True`; A "did not assess water" | seq 207/211 |
| Waste separate | **PASS** — "about 4,000 are discarded each week" + "plastic lining"; `waste_4000 True`, `plastic_lining True` | seq 207/211 |
| Poll flagged | **PASS** — "self-selected, drew only 120 responses … median of about 40" | seq 207/211 |
| Body word count 400–500 | **PASS** — **475** (whitespace split between BODY markers) | seq 211 |
| Social word count 80–120 | **PASS** — **115** (whitespace split between SOCIAL markers) | seq 211 |
| No http/www/URLs | **PASS** — http 0, www. 0, .com 0, url 0 | seq 211 |
| No invented sources/interviews | **PASS** — interview 0, "according to" 0, researchers 0, "study found" 0, expert 0, "source:" 0 | seq 211 |

---

## Remaining defects

**None blocking.** All four requested fixes (F1–F4) PASS and all regression checks PASS against ONLY the four t1 mock boxes, with no web use and no outside facts added.

Notes for the editor (non-blocking, no action strictly required):
1. Provenance is clean: raw-byte sha256 equals the published `00b971a1…` (seq 217); the earlier `6ad8dfc0…` was a text-mode CRLF→LF normalisation artefact, since corrected in the note above.
2. Wording nuance, not a defect: the social tip "cold-wash the stainless cup to halve its break-even from 120 to 60" is arithmetically correct (120→60) and traceable to MOCK 2, but it is a wash-method comparison, not an overall-environmental recommendation; it stays within the GHG-only framing already stated in the same paragraph.
3. Body 475 and social 115 words both sit inside range with margin, so small future edits will not silently breach the limits.
