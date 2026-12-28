# Curate — findings and outstanding review

- CSV has no header. Explicit 13-column schema used; all 64 records parsed.
- Binary: 32 raw mismatches caused by lost leading zeros; all resolve after six-character normalization. Keep TEXT in SQLite.
- English labels: 26 differences in CSV, including dropped spaces. Use basic JS label explicitly as source label; never merge this with the Unicode name or Wilhelm translation title.
- Source OD: numeric ordering is unique but its meaning is unverified; preserve it, do not call it King Wen order.
- 384 line entries, all six entries per record contain text and comments; this is a structural check, not translation accuracy or completeness of other textual features.
- Two Markdown image links missing; no substitute images claimed.
- Notebook requires parser repair and reliable section boundaries; static inspection only, upstream notebook and Deno SQL migration were not executed. Migration deletes source table; use a backup and build fresh database instead.
- Publisher lists 1967 edition, copyright 1968; upstream README claims public domain since 2020. No legal conclusion. Full translation, original image and Jung foreword omitted from archive.
- 777 labels Khien, Khwan, Li, Tui and Khan are review candidates. Kan is left unresolved, given spelling ambiguity. Category numbers are not hexagram numbers.
- Biological mapping: standard code facts separate from arbitrary 2-bit base encoding. 24 permutations are only the base-code bijections under the fixed adjacent-pair convention, not the full set of 64! possible arbitrary pairings.
