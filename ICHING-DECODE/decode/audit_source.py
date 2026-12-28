"""Audit a user-provided checkout without executing upstream code."""
import argparse,csv,hashlib,json,re
from pathlib import Path
from collections import Counter
from .core import ROOT,bits,unicode_info,TRIGRAMS

def read_js(p):
    s=p.read_text(encoding="utf-8").strip()
    s=re.sub(r"^export default\s+","",s).rstrip(";")
    # Upstream basic file uses a JS-style trailing comma.
    s=re.sub(r",\s*\]$","]",s)
    return json.loads(s)

def jpeg_info(p):
    b=p.read_bytes()
    if b[:2]!=b"\xff\xd8": raise ValueError("not JPEG")
    i=2; segments=[]; dims=None
    while i+4<=len(b) and b[i]==255:
        marker=b[i+1]
        if marker==0xda: segments.append({"marker":"SOS","offset":i}); break
        length=int.from_bytes(b[i+2:i+4],"big")
        if length<2 or i+2+length>len(b): raise ValueError("invalid segment length")
        body=b[i+4:i+2+length]
        segments.append({"marker":f"FF{marker:02X}","length":length})
        if marker in (0xc0,0xc1,0xc2):
            dims={"width":int.from_bytes(body[3:5],"big"),"height":int.from_bytes(body[1:3],"big"),"components":body[5],"progressive":marker==0xc2}
        i+=2+length
    end=b.rfind(b"\xff\xd9")
    return {"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),"jfif":b[6:11]==b"JFIF\0","dimensions":dims,"pre_scan_segments":segments,"eoi_at_end":end==len(b)-2,"bytes_after_last_eoi":len(b)-end-2 if end>=0 else None,"scope":"header and terminal marker only; not exhaustive metadata or steganography"}

def audit(src):
    tree=json.loads((ROOT/"scout/tree.json").read_text())
    manifest=[]
    for e in tree["tree"]:
        if e["type"]!="blob": continue
        p=src/e["path"]
        b=p.read_bytes() if p.exists() else (b"" if e["path"]==".gitignore" and e["size"]==0 else None)
        git_hash=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest() if b is not None else None
        manifest.append({"path":e["path"],"source_git_blob":e["sha"],"size":e["size"],"sha256":hashlib.sha256(b).hexdigest() if b is not None else None,"verified_git_blob":git_hash==e["sha"],"verification_note":"empty blob reconstructed from tree metadata" if not p.exists() and b==b"" else "retrieved bytes" if b is not None else "missing"})
    base=read_js(src/"data/i-ching-basic.js")
    full=read_js(src/"data/iching_wilhelm_translation.js")
    records=list(full.values())
    columns=["hex","hex_font","binary","english","od","pinyin","trad_chinese","wilhelm_above","wilhelm_below","wilhelm_symbolic","wilhelm_image","wilhelm_judgment","wilhelm_lines"]
    with (src/"data/iching_wilhelm_translation.csv").open(encoding="utf-8",newline="") as f:
        rows=list(csv.reader(f,delimiter=";"))
    by_hex={int(r[0]):dict(zip(columns,r,strict=True)) for r in rows}
    differences=Counter(); bad=[]; missing=[]; empty=[]; extra=[]
    for r in records:
        h=r["hex"]; csvrow=by_hex[h]
        for k in columns:
            x=r[k]; y=csvrow[k]
            equal=(x==json.loads(y) if isinstance(x,dict) else int(x)==int(y) if k=="od" else str(x)==y)
            if not equal: differences[k]+=1
        if bits(r["binary"])!=bits(csvrow["binary"]):bad.append(h)
        lines=r["wilhelm_lines"]
        extra.extend((h,k) for k in lines if k not in list("123456"))
        for l in "123456":
            if l not in lines: missing.append((h,l)); continue
            for k in ["text","comments"]:
                if not lines[l].get(k,"").strip():empty.append((h,l,k))
    md=(src/"data/iching_willhelm_markdown.md").read_text()
    image_refs=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",md)
    notebook=json.loads((src/"create_data.ipynb").read_text())
    cleaned=[]
    for r in sorted(base,key=lambda x:x["hex"]):
        p=bits(r["binary"])
        cleaned.append({"hex":r["hex"],**unicode_info(r["hex"]),"chinese":r["trad_chinese"],"pinyin":r["pinyin"],"source_english_label":r["english"],"binary":p,"source_od":int(r["od"]),"upper_trigram":TRIGRAMS[p[:3]],"lower_trigram":TRIGRAMS[p[3:]],"source_blob":"5c573271a2dcca36f5794b26dbe8f18a7c825e73"})
    report={"source_tree":tree["sha"],"files":manifest,"records":len(records),"basic_records":len(base),"unique_patterns":len({bits(r["binary"]) for r in records}),"unicode_mismatches":[r["hex"] for r in records if r["hex_font"]!=unicode_info(r["hex"])["symbol"]],"distinct_od":len({int(r["od"]) for r in records}),"js_binary_types":dict(Counter(type(r["binary"]).__name__ for r in records)),"csv_rows":len(rows),"csv_column_widths":dict(Counter(map(len,rows))),"csv_js_raw_differences":dict(differences),"csv_binary_mismatches_after_normalization":bad,"line_entries":sum(len(r["wilhelm_lines"]) for r in records),"missing_lines":missing,"empty_line_fields":empty,"extra_lines":extra,"base_vs_full_mismatches":[r["hex"] for r in base if any(v!=full[str(r["hex"])][k] for k,v in r.items())],"missing_markdown_images":[p for p in image_refs if not (src/"data"/p).exists()],"notebook_static_issue":"json.load reads i-ching-basic.js despite export default and trailing JS comma; notebook not executed","notebook_cells":len(notebook["cells"]),"wheel":jpeg_info(src/"iching_wheel.jpg")}
    return report,cleaned

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("source",type=Path);parser.add_argument("--output",type=Path,default=ROOT/"evidence/source_audit.json");parser.add_argument("--records",type=Path,default=ROOT/"sourced/hexagrams.json")
    a=parser.parse_args(); result,records=audit(a.source)
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    a.records.write_text(json.dumps(records,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("files","wheel")},indent=2))
