# SOPHOS — MENTOR | ICHING-DECODE field guide

## OBSERVE
Open the source audit, inspect the matrix SVG in a browser, then read the original wheel. Identify which labels are facts from the data and which are symbolic interpretations. Do not run unknown upstream scripts.

## GUIDED
1. Run python3 -m decode.query 3. Identify top and bottom trigrams.
2. Run python3 -m decode.query bits:000000. Explain why this uses a string rather than integer zero.
3. In a Python REPL, import change_line, complement and reverse from decode.core. Try pattern 010001. Traditional line 1 is bottom, so changing it yields 010000. Check reversal 100010 and complement 101110.
4. Open the database and run SELECT hex, binary, chinese FROM hexagram ORDER BY hex LIMIT 8; followed by SELECT * FROM relation WHERE source=3;.
5. Read the 24 encoding experiments; compare the stop-pattern sets and explain why the result is not unique.
6. Inspect the 777 Column 46 bridge. Distinguish an attested spelling from a normalized trigram candidate.

## INDEPENDENT
Create a new test validating the involution of your chosen transformation. Explain why each vertex has six neighbours and why 64 × 6 / 2 = 192 edges. Then independently transcribe five legible source wheel labels with confidence levels. Record uncertainty and provenance.

## One-shot follow-on prompt
Build an extension to this lab that accepts a human-transcribed wheel CSV (ring, displayed_index, hexagram_pattern, codon, displayed_amino_acid, image_locator, confidence). Validate each field, detect duplicates, compare standard-code amino acids, and compare candidate encodings. Do not silently repair ambiguous entries. Return a reproducible report, evidence IDs, tests and a discrepancy table. Do not claim a historical or biological link from combinatorial matching.

## Cheat sheet
- bit string: fixed-width representation
- trigram: 3 binary lines, 8 possibilities
- hexagram: 2 trigrams, 64 possibilities
- complement: invert all lines
- reversal: reverse line order
- line change: flip exactly one bit; traditional lines counted bottom-up
- bijection: one-to-one and onto mapping
- hypercube: graph with vertices as six-bit strings and edges for Hamming distance 1
- codon: RNA triplet; standard code maps 61 sense codons to 20 amino acids and 3 to stop
- provenance: source URL, version, exact record locator and verification status
