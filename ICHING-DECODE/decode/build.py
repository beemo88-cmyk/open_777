"""Build deterministic data products, SQLite index and two original diagrams."""
import csv,json,sqlite3,math
from collections import Counter
from pathlib import Path
from .core import ROOT,load_records,relationships,TRIGRAMS
from .codon_mapping import mapping,STANDARD,experiment
def write(path,obj):
    (ROOT/path).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def csv_write(path,rows):
    with (ROOT/path).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def build():
    rows=load_records()
    edges=relationships(rows)
    write("forge/relationships.json",edges)
    csv_write("sourced/hexagrams.csv",rows)
    codons=[{"hex":r["hex"],"binary":r["binary"],"experimental_rna":mapping(r["binary"]),"standard_code_aa":STANDARD[mapping(r["binary"])],"mapping_status":"arbitrary_bijection"} for r in rows]
    csv_write("prove/codon_experiment.csv",codons)
    alternatives=experiment([r["binary"] for r in rows])
    write("prove/24_encoding_experiments.json",alternatives)
    summary={"hexagrams":len(rows),"trigrams":len(TRIGRAMS),"unique_codons":len({x["experimental_rna"] for x in codons}),"sense_codons":sum(x["standard_code_aa"]!="*" for x in codons),"stop_codons":sorted(x["experimental_rna"] for x in codons if x["standard_code_aa"]=="*"),"distinct_amino_acids":len({x["standard_code_aa"] for x in codons}-{"*"}),"tested_bijections":len(alternatives),"all_bijections_cover_64":all(x["unique_codons"]==64 for x in alternatives),"single_line_edges":sum(e["relation"]=="single_line_change" for e in edges),"complement_pairs":sum(e["relation"]=="complement" for e in edges)//2,"self_reversing_hexagrams":[e["source"] for e in edges if e["relation"]=="reverse" and e["source"]==e["target"]],"conclusion":"Equal cardinality and explicit bijections only; no evidence of biological or historical connection."}
    write("prove/experiment_results.json",summary)
    db=ROOT/"forge/iching.sqlite"
    if db.exists(): db.unlink()
    with sqlite3.connect(db) as c:
        c.executescript((ROOT/"forge/schema.sql").read_text())
        c.executemany("INSERT INTO hexagram VALUES (:hex,:symbol,:codepoint,:unicode_name,:chinese,:pinyin,:source_english_label,:binary,:source_od,:upper_trigram,:lower_trigram,:source_blob)",rows)
        c.executemany("INSERT INTO relation VALUES (?,?,?,?)",[(e["source"],e["relation"],e["target"],e.get("line")) for e in edges])
        c.executemany("INSERT INTO codon VALUES (:hex,:binary,:experimental_rna,:standard_code_aa,:mapping_status)",codons)
        bridges=json.loads((ROOT/"bridge/taoism_column_46.json").read_text())
        c.executemany("INSERT INTO taoism_bridge VALUES (?,?,?,?,?)",[(r["category"],r["source_value"],r["csv_line_end"],r["source_git_blob"],json.dumps(r["candidate_links"])) for r in bridges])
        assert c.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
    # Original 8 by 8 diagram: upper trigram rows, lower trigram columns.
    t=list(sorted(TRIGRAMS))
    by={r["binary"]:r for r in rows}
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1000" viewBox="0 0 1120 1000"><rect width="1120" height="1000" fill="#f9f6ee"/><g font-family="sans-serif" fill="#1c2928"><text x="56" y="54" font-size="30" font-weight="bold">I Ching | 64-state trigram matrix</text><text x="56" y="84" font-size="16">Rows: upper trigram • columns: lower trigram • binary read top to bottom</text>']
    for j,b in enumerate(t):
        x=180+j*112
        svg.append(f'<text x="{x+52}" y="126" text-anchor="middle" font-size="15">{TRIGRAMS[b]} · {b}</text>')
    for i,a in enumerate(t):
        y=150+i*100
        svg.append(f'<text x="165" y="{y+45}" text-anchor="end" font-size="15">{TRIGRAMS[a]} · {a}</text>')
        for j,b in enumerate(t):
            x=180+j*112;r=by[a+b]
            svg.append(f'<rect x="{x}" y="{y}" width="104" height="92" rx="7" fill="white" stroke="#b9cbc0"/>')
            for k,bit in enumerate(a+b):
                yy=y+10+k*8
                for xx,w in [(x+24,56)] if bit=="1" else [(x+24,24),(x+56,24)]:
                    svg.append(f'<rect x="{xx}" y="{yy}" width="{w}" height="5" rx="1" fill="#254d49"/>')
            svg.append(f'<text x="{x+52}" y="{y+78}" text-anchor="middle" font-size="14">#{r["hex"]} • {r["binary"]}</text>')
    svg.append('</g></svg>')
    (ROOT/"visuals/trigram_matrix.svg").write_text("".join(svg))
    # Original diagram of arbitrary mapping, not a reproduction of upstream wheel.
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="#f8f5ef"/><g font-family="sans-serif" fill="#20322e"><text x="540" y="52" text-anchor="middle" font-size="28" font-weight="bold">64 configurations | experimental codon wheel</text><text x="540" y="82" text-anchor="middle" font-size="16">Arbitrary encoding: 00=A, 01=C, 10=G, 11=U • Not the source wheel</text>']
    for i,r in enumerate(sorted(codons,key=lambda x:x["binary"])):
        ang=2*math.pi*i/64-math.pi/2
        offset=lambda rad:(540+rad*math.cos(ang),570+rad*math.sin(ang))
        x,y=offset(440);xx,yy=offset(344)
        col="#b94b37" if r["standard_code_aa"]=="*" else "#356c66"
        svg.append(f'<line x1="{xx:.1f}" y1="{yy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="1.5"/>')
        rotate=i*360/64-90
        if 90<rotate<270: rotate+=180
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({rotate:.2f} {x:.1f} {y:.1f})" text-anchor="middle" font-size="13" fill="{col}">{r["hex"]} · {r["experimental_rna"]} · {r["standard_code_aa"]}</text>')
    svg.append('<circle cx="540" cy="570" r="300" fill="#e2ece4" stroke="#9fb5aa"/><text x="540" y="550" text-anchor="middle" font-size="52" font-weight="bold">2⁶ = 4³ = 64</text><text x="540" y="594" text-anchor="middle" font-size="20">Mathematical bijection only</text><text x="540" y="626" text-anchor="middle" font-size="16">Red labels: standard-code stop codons (*)</text></g></svg>')
    (ROOT/"visuals/experimental_codon_wheel.svg").write_text("".join(svg))
    print(json.dumps(summary,indent=2))
if __name__=="__main__": build()
