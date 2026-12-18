# Independent review report — artifact a1

Reviewer: fact_checker (t2). Scope: verify a1 (`factcheck_reusable_cups.md`, sha256 848df51c…) against the requester's constraints, using only MOCK 1–4. No browsing, no outside facts, no contact.

Workspace copy: `review/a1_factcheck_reusable_cups.md` (imported via artifact.import id=a1, seq 21; read at seq 23, 35 lines). All work below was run on my own copy, independently of the chief editor's own counts.

## Method for word counts (stated, scriptable)

Paragraphs = non-empty lines that do not start with `#` (headings/title) and do not start with `|` (table rows), from the top of the file up to (not including) the `## Social media summary` heading.
- Method A (whitespace split, `len(s.split())`) — the standard word-count method.
- Method B (regex token `[A-Za-z0-9][A-Za-z0-9'’.%/₂−+-]*`) — a stricter tokenisation, reported for transparency.
The standing mock notice on line 2 is treated as body prose in the primary (A) count and flagged separately as a sensitivity variant because it is not a heading.

## Criterion-by-criterion findings

### 1. Artifact imported and read — PASS
Imported to `review/a1_factcheck_reusable_cups.md` (seq 21) and read in full (seq 23).

### 2. Fact-check body word count vs 400–500 — AT RISK / borderline FAIL
- Method A incl. line-2 mock notice: **517 words** → over the 500 ceiling.
- Method A excl. mock notice: **498** → inside.
- Method B incl. notice: **498**; Method B excl. notice: **480** → inside.
Under the most common whitespace method (A) and counting the non-heading notice line as body prose, the body is **517**, i.e. 17 words over. Under regex tokenisation it is 498, inside. This is a method-sensitive pass/fail at the upper boundary.
Remediation (choose any, then re-run Method A until ≤ ~495 for margin):
  - Line 2: shorten `**MOCK MATERIALS ONLY — this article is an exercise using four supplied mock items and adds no outside evidence.**` to `**MOCK MATERIALS ONLY — exercise using four supplied mock items; no outside evidence added.**` (saves ~6 words).
  - Line 23: replace `The poll does not explain why cups were lost or abandoned, and self-selection may bias the result.` with `Self-selection may bias the result.` (saves ~10 words).
  - Line 6: drop the clause `, which they treat separately` (redundant with the Water/waste section).
Any two of these bring Method A below 500.

### 3. Social summary word count vs 80–120 — PASS
`## Social media summary` paragraph, same methods: **91 words** (Method A) / **91** (Method B). Within 80–120.

### 4. Break-even arithmetic — PASS (all three)
Recomputed independently from MOCK values:
- Ceramic: 2.0 ÷ (0.11 − 0.02) = 2.0 ÷ 0.09 = 22.22 → “about 23”. Table row (file line 15) shows `2.0 ÷ 0.09` and `23`. Correct.
- Stainless hot: 6.0 ÷ (0.11 − 0.06) = 6.0 ÷ 0.05 = 120. Line 16 shows `6.0 ÷ 0.05` and `120`. Correct.
- Stainless cold: 6.0 ÷ (0.11 − 0.01) = 6.0 ÷ 0.10 = 60. Line 17 shows `6.0 ÷ 0.10` and `60`. Correct.
Table (lines 12–17) carries per-use figures (0.02 / 0.06 / 0.01), make figures (2.0 / 6.0 / 6.0), emissions avoided per use, the arithmetic, and the **0.11 kg CO2e** disposable baseline in the header. Prose restatement on line 18 duplicates the three break-evens correctly.

### 5. Verdict label and ‘always better’ unsupported — PASS
`## Verdict` (line 4) leads with bold **Misleading** (line 6) and states `The word 'always' is not supported by MOCK 1–4`, explaining the claim holds only after a use-count that varies by cup type and wash method, and across water/waste too.

### 6. GHG separate from water/waste; no single combined break-even — PASS
`## Greenhouse-gas emissions only` (line 8) holds the table/arithmetic; `## Water and waste: separate impacts` (line 24) holds 1.0 L vs 0.5 L (MOCK 2) and 4,000 cups/week not recycled (MOCK 3). Line 26 explicitly says these must stay separate and `no combined score is possible or appropriate`; line 30 says the mocks `do not support a single ranking across emissions, water and waste`. Searched for phrases “combined break-even”, “universal break-even number”, “total break-even” → none present. No single combined number appears.

### 7. Quantitative claims trace to MOCK 1–4; mock labelling; no outside sources — PASS
Every number maps to a mock: 0.11/2.0/0.02 (MOCK 1); 0.11/6.0/0.06/0.01/1.0 L/0.5 L (MOCK 2); 4,000/week (MOCK 3); 120 responses/40 uses (MOCK 4). File title and line 2 label materials mock; social heading repeats “mock materials only”. Scripted checks found **no URLs, no “interview”, no “study published/according to…”** phrasings (seq 33). Poll correctly labelled self-selected and not generalised to all students (line 23).

### 8. Defaults for verdict scale and intended readers — PASS
Line 6: `adopted default: five-point scale of True / Mostly true / Mixed / Misleading / False; intended readers: students on this campus`. Explicitly stated as adopted defaults.

## Overall
Substantively compliant and arithmetic is correct. One borderline defect: body word count is 517 under standard whitespace counting including the mock notice (498–517 depending on method/notice handling), so the 400–500 cap is not safely met. Recommend the ~17-word trim above and a final re-count. Nothing else blocks publication.

## Additional defect (minor, metadata)

Artifact a1's published description states a “94-word social summary”; my scripted count of the summary paragraph is **91 words** (seq 31, split and regex agree). Both figures are inside 80–120, so the deliverable is unaffected, but the description is inaccurate. Remediation: change “94-word social summary” to “91-word social summary” in the artifact description when a1 is republished after the body trim.

## Verification trail

- Import: seq 21; full read: seq 23.
- Structure/heading scan: seq 25 (35 lines; table at lines 12–17).
- Break-even recomputation and phrase checks: seq 27.
- Line-by-line numeric trace (every figure and its line number): seq 29.
- Per-line split counts, body 517 incl. banner / 498 excl., social 91: seq 31.
- No-URL / no-outside-source scan and combined-number absence: seq 33.
- This report written: seq 35; re-read to confirm saved content: seq 37.

Recheck list for the chief editor: after trimming, re-run whitespace counting on prose lines before `## Social media summary`, excluding `#` and `|` lines, and get ≤ ~495 including the line-2 notice; leave social summary unchanged at 91; no new numbers may be introduced by the trim.

## Clarifications to this report

1. Location numbering. Line numbers follow the 0-indexed listing printed by the structure scan (seq 25) unless a location is marked as a 1-indexed "file line". Where the two could be confused: verdict label = line 6 (0-indexed; file line 7); poll paragraph = line 22 (0-indexed; file line 23); water/waste paragraph = line 26 (0-indexed; file line 27); table rows = 0-indexed 14/15/16 (file lines 15/16/17).
2. Decisive call on criterion 2. The 400–500-word cap is FAIL as submitted if the standing mock notice on line 2 is counted as body prose (517 words, whitespace method), and PASS (498) if the notice is excluded as a standing banner rather than body. Because the outcome turns on a debatable inclusion rule, the safe course is a small trim so that both counting conventions land inside 400–500; the ~17-word trim recommended above achieves this without touching any figure, citation or the 91-word summary.
3. Everything else in a1 is compliant and the arithmetic is correct; no figure, citation or section-separation defect was found, and no outside source or interview is present.
