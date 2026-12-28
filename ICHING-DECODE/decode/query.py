"""Search by hexagram index, six-bit pattern, Chinese, pinyin or name."""
import argparse,json
from .core import load_records,bits,relationships
from .codon_mapping import mapping,STANDARD
def search(q):
    rows=load_records(); q=q.strip()
    if q.startswith("bits:"):
        return [r for r in rows if r["binary"]==bits(q[5:])]
    if q.isdigit():return [r for r in rows if r["hex"]==int(q)]
    return [r for r in rows if any(q.casefold() in str(r[k]).casefold() for k in ["chinese","pinyin","source_english_label","unicode_name","symbol"])]
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("query");a=p.parse_args()
    found=search(a.query); edges=relationships(load_records())
    for r in found:
        codon=mapping(r["binary"])
        r["experimental_codon"]={"rna":codon,"aa":STANDARD[codon],"status":"arbitrary mapping"}
        r["relationships"]=[e for e in edges if r["hex"] in (e["source"],e["target"])]
    print(json.dumps(found,ensure_ascii=False,indent=2))
