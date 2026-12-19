# Narrow re-check of corrected artifact a3

Reviewer: fact_checker (t4). Scope: ONLY the five items named in the task. No browsing; evidence limited to the requester's MOCK 1-4. Work run on my own imported copy.

Copy: `incoming/a3_factcheck.md` (artifact.import id=a3, seq 72; read at seq 75, 36 lines). Scripted checks at seq 79.

## Method (stated, scriptable)

Body prose = non-empty lines not starting with `#` (title/headings) and not starting with `|` (table rows), from the top of the file up to but not including the `## Social media summary` heading (line 33). Word count = `len(line.split())` (whitespace splitting). The line-3 mock banner is counted separately and reported both ways. Social summary = the single prose line 35.

## Item-by-item

### (a) Body word count 400-500 — PASS
Prose lines: 7, 11, 19, 23, 27, 31.
- Excluding the line-3 mock banner: **476** words (regex-token variant 459).
- Including the line-3 mock banner (14 words): **490** words (regex variant 472).
Both conventions land inside 400-500, with 10 words of headroom at the worst case. The a1 defect (517 incl. banner) is resolved.

### (b) Social-summary word count 80-120 — PASS
Line 35: **91** words by whitespace splitting (91 by regex tokens). Inside 80-120.
Annotation (metadata only, not a body defect): the a3 published description says "Social summary 94 words"; the scripted count is 91. The text meets the range, but the description number should be corrected on any republication (same 94-vs-91 slip as a1).

### (c) Table baseline and break-evens — PASS
- Line 13 header: `Emissions avoided per use vs 0.11 kg disposable`; the 0.11 kg CO2e disposable baseline also appears in prose at line 11 (and social line 35).
- Line 15 (ceramic, commercial wash): make 2.0, use 0.02, `0.11 − 0.02 = 0.09`, `2.0 ÷ 0.09`, break-even 23. Recompute 2.0/0.09 = 22.22 → about 23. Correct.
- Line 16 (stainless hot): make 6.0, use 0.06, `0.11 − 0.06 = 0.05`, `6.0 ÷ 0.05`, 120. 6.0/0.05 = 120. Correct.
- Line 17 (stainless cold): make 6.0, use 0.01, `0.11 − 0.01 = 0.10`, `6.0 ÷ 0.10`, 60. 6.0/0.10 = 60. Correct.
Per-use figures match MOCK 1-2 (0.02 / 0.06 / 0.01). Prose restatement line 19 matches. Unchanged and correct.

### (d) Labels, scale, readers, mock labelling, no outside sources — PASS
- `**Misleading**` with `five-point scale of True / Mostly true / Mixed / Misleading / False` and `intended readers: students on this campus`: line 7.
- Visible mock labelling: title line 1 and `MOCK MATERIALS ONLY` banner line 3 (`...no outside evidence added`); social heading line 33 repeats `(mock materials only)`.
- Outside sources: no `http://`, `https://` or `www.` strings; no `interview` string. Every quantitative figure in the read text traces to MOCK 1 (2.0 / 0.02 / 0.11), MOCK 2 (6.0 / 0.06 / 0.01 / 1.0 L / 0.5 L / 0.11), MOCK 3 (4,000/week, no recycling) or MOCK 4 (120 responses, 40 uses median).

### (e) No single combined break-even across emissions, water and waste — PASS
GHG arithmetic sits in `## Greenhouse-gas emissions only` (heading line 9); water/waste in `## Water and waste: separate impacts` (heading line 25). Line 27 states water and waste `stay separate from the greenhouse-gas arithmetic` and that `no combined score is appropriate`. Line 19 calls the three figures `separate greenhouse-gas break-even points, not one universal environmental number`; line 31 says no single ranking across emissions, water and waste. Scripted search for `combined break-even`, `universal break-even number`, `total break-even`: none. The only `combined score` occurrence (line 27) is the negating sentence.

## Overall
All five re-check items PASS. One non-blocking metadata defect: a3's published description states a 94-word social summary; the scripted count is 91 (text itself is compliant). Correct the description if a3 is republished.
