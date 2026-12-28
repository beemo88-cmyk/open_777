# ICHING-DECODE — Lab 001 v0.1.0

Vayto777 / SOPHOS — MENTOR. Investigation completed 2026-12-28. Python 3.12; standard library only.

## Start
From this directory:
```bash
python3 -m decode.build
python3 -m unittest discover -s prove -v
python3 -m decode.query 3
python3 -m decode.query bits:000000
python3 -m decode.query qián
```

Open visuals/trigram_matrix.svg and visuals/experimental_codon_wheel.svg in a browser. The second is an explicitly arbitrary experimental encoding, not the upstream image. Open forge/iching.sqlite using a SQLite browser or Python sqlite3.

## Six investigations
1. SCOUT/SOURCED: pinned complete Git tree, 10 verified blobs (empty .gitignore reconstructed from manifest), 64 source-derived structured facts, 384 structurally inspected line entries, discrepancy audit. Original translation and wheel not redistributed.
2. DECODE: Unicode, fixed-width binary, top-to-bottom trigrams, traditional bottom-up line numbering.
3. PROVE: all six single-line neighbours per hexagram, 192 undirected edges, 32 complement pairs, 8 self-reversals.
4. ASSET: actual wheel retrieved and visually inspected, JPEG header and end marker examined, source hash preserved; incomplete wheel transcription and steganography not claimed.
5. CODONS: explicit 2-bit mapping; 24 base permutations tested, each bijective. NCBI standard-code facts separated from arbitrary correspondences.
6. BRIDGE: actual open_777 Column 46 extracted from pinned blob; 17 populated attestations with 11 candidate links. No historical equivalence inferred.

## Key files
- scout/sources.json and tree.json — provenance
- evidence/source_audit.json, wheel_observations.md and test_results.txt — measured results
- sourced/hexagrams.json and .csv — source-derived basic data, no full translation
- forge/iching.sqlite, relationships.json, ontology.json and schema.sql — knowledge organization
- prove/codon_experiment.csv, experiment_results.json and 24_encoding_experiments.json — tested outputs
- bridge/taoism_column_46.json — historic source attestations
- manuals/FIELD-GUIDE.md — exercises
- curate/REVIEW.md and nexus/ROADMAP.md — unresolved issues and next steps
- sourced/UPSTREAM-LICENSE — upstream MIT notice

## Re-audit upstream (optional, requires authorized access)
```bash
git clone https://github.com/adamblvck/iching-wilhelm-dataset.git ../upstream-iching
python3 -m decode.audit_source ../upstream-iching --output /tmp/iching-audit.json --records /tmp/iching-records.json
```
Compare reported blob hashes against scout/tree.json before trusting results. The master branch can change; our snapshot has tree SHA 3a398b51451cdd9632f87b43ca51be79a777b3e7. To rebuild the 777 bridge from an authorized local copy of the exact pinned CSV: python3 -m decode.bridge_777 /path/to/liber_777.csv.

## Scope
This is a standalone derivative lab, not a commit to either source repository. No external execution or dependencies. Translation content rights and artwork redistribution rights are unresolved; source links and structural evidence are included instead. Symbolic, mathematical and biological relationships are separately typed. See review notes for limitations.
