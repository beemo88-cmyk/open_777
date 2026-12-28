"""Hexagram transformations. Throughout, bit 0 is the TOP visual line."""
from itertools import product
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIGRAMS = {"111":"heaven","000":"earth","001":"thunder","010":"water","100":"mountain","011":"lake","101":"fire","110":"wind"}

def bits(value):
    if isinstance(value, bool) or not isinstance(value, (int,str)):
        raise ValueError("expected an integer or string of binary digits")
    s = str(value)
    if not re.fullmatch(r"[01]{1,6}", s):
        raise ValueError(f"invalid hexagram: {value!r}")
    return s.zfill(6)

def complement(pattern):
    return bits(pattern).translate(str.maketrans("01","10"))

def reverse(pattern):
    return bits(pattern)[::-1]

def swap_trigrams(pattern):
    s=bits(pattern); return s[3:]+s[:3]

def change_line(pattern, traditional_line):
    """Traditional line 1 is bottom; line 6 is top."""
    if not isinstance(traditional_line,int) or isinstance(traditional_line,bool) or not 1<=traditional_line<=6:
        raise ValueError("traditional line number must be 1..6")
    s=bits(pattern); i=6-traditional_line
    return s[:i]+("0" if s[i]=="1" else "1")+s[i+1:]

def unicode_info(n):
    if not isinstance(n,int) or isinstance(n,bool) or not 1<=n<=64: raise ValueError("hexagram index 1..64")
    c=chr(0x4dc0+n-1)
    return {"symbol":c,"codepoint":f"U+{ord(c):04X}","unicode_name":unicodedata.name(c)}

def load_records(path=ROOT/"sourced/hexagrams.json"):
    records=json.loads(Path(path).read_text())
    if len(records)!=64 or {r["hex"] for r in records}!=set(range(1,65)):
        raise ValueError("missing or duplicate index")
    if {r["binary"] for r in records}!={"".join(x) for x in product("01",repeat=6)}:
        raise ValueError("patterns are not the full six-bit space")
    for r in records:
        if r["symbol"]!=unicode_info(r["hex"])["symbol"]: raise ValueError("symbol mismatch")
    return records

def relationships(records):
    ids={r["binary"]:r["hex"] for r in records}
    edges=[]
    for s,n in ids.items():
        for relation,fn in [("complement",complement),("reverse",reverse),("swap_trigrams",swap_trigrams)]:
            edges.append({"source":n,"relation":relation,"target":ids[fn(s)]})
        for line in range(1,7):
            target=ids[change_line(s,line)]
            if n<target: edges.append({"source":n,"relation":"single_line_change","target":target,"line":line})
    return edges
