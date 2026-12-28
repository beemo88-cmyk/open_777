# HUMAN-DESIGN-DECODE v0.1.0 — OPEN-777 NEXUS
SOPHOS — MENTOR | 28 December 2026

Public-source integration companion to the complete private OPEN-777-DECODE v3.0 research archive. This repository already contains ICHING-DECODE and the original OPEN-777 correspondence CSV. The builder joins them directly by hexagram number and exact source cell, adds status-labelled candidate trigram links, and generates a queryable SQLite database. It never touches the earlier private index or the existing app.

## Quick start
Python 3.12+ (standard library only for this public builder).
```bash
cd HUMAN-DESIGN-DECODE
python3 build_public.py
python3 -m unittest -v test_public
python3 query.py summary
python3 query.py gate 1
python3 query.py key 2
```
## Results
64 gate-to-hexagram joins, 384 lines, 36 channels, 17 exact Taoism correspondence cells, 11 candidate trigram links, 176 candidate gate paths. Six public-subset tests passed. SQLite integrity and foreign-key checks passed.

The full private research run also passed 24 tests (saved log), verified 62 upstream blobs, investigated PNG/SVG/font structure, and produced a larger combined graph. Its private source-text index and full database are not republished here. Binary screenshots, font bytes, and decoded glyph outlines are intentionally not reproduced; source hashes and analytical findings remain available.

The full ephemeris backend and upstream Jest suite were not executed because dependencies were unavailable. One fixture line differs (personality Mercury); all 26 gate IDs match. This module's solar/JD calculation is educational and not a production ephemeris. Numerical results do not establish Human Design personality claims or equivalence between earlier symbolic systems.

Source: https://github.com/adamblvck/free-human-design/tree/main (tree e150b720472db9222b59ca5dc1f34020be67218e). Included upstream code is unmodified; retain its LICENSE and NOTICE. The separate Python reconstruction introduces a proposed six-color correction and returns both antipodal midpoint alternatives.
