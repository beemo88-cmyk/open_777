"""Extract only relevant, explicitly sourced cross-system records."""
import csv,hashlib,json,re,sys
from pathlib import Path
from .core import ROOT
SOURCE="https://github.com/beemo88-cmyk/open_777/blob/master/docs/liber_777.csv"
EXPECTED="c30eee89e1988ff42946a14d4ad0595525dc2158"
CANDIDATES={"Khien":("heaven","111"),"Khwan":("earth","000"),"Li":("fire","101"),"Tui":("lake","011"),"Khan":("water","010")}
def extract(path):
    raw=Path(path).read_bytes()
    digest=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if digest!=EXPECTED: raise ValueError("777 source does not match inspected blob")
    output=[]
    with Path(path).open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f)
        for r in reader:
            col=r["46- System of Taoism"].strip()
            if col in ("","..."): continue
            candidates=[{"term":term,"candidate_trigram":name,"binary_top_to_bottom":b,"status":"candidate_requires_edition_review"} for term,(name,b) in CANDIDATES.items() if re.search(r"\b"+term+r"\b",col)]
            output.append({"category":r["Category"],"csv_line_end":reader.line_num,"column":"46- System of Taoism","source_value":col,"source_url":SOURCE,"source_git_blob":digest,"candidate_links":candidates,"unresolved_kan":bool(re.search(r"\bKan\b",col)),"status":"source_attestation_only"})
    return output
if __name__=="__main__":
    rows=extract(sys.argv[1])
    (ROOT/"bridge/taoism_column_46.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
    print(f"Bridge: {len(rows)} populated rows; {sum(len(r['candidate_links']) for r in rows)} candidate links")
