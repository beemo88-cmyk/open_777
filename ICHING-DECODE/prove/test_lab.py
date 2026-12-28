import unittest,json,csv,sqlite3
from collections import Counter
from pathlib import Path
from decode.core import *
from decode.codon_mapping import *
class TestLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load_records()
        cls.by={r["hex"]:r["binary"] for r in cls.rows}
        cls.edges=relationships(cls.rows)
    def test_01_patterns(self): self.assertEqual(len(set(self.by.values())),64)
    def test_02_types(self): self.assertTrue(all(isinstance(p,str) and len(p)==6 for p in self.by.values()))
    def test_03_invalid(self):
        for bad in [True,"",None,"100002","0000000","-1",1.0]:
            with self.assertRaises(ValueError): bits(bad)
    def test_04_unicode(self):
        for r in self.rows: self.assertEqual(r["symbol"],chr(0x4dc0+r["hex"]-1))
    def test_05_orientation(self):
        self.assertEqual(self.by[3],"010001")
        self.assertEqual(change_line("000000",1),"000001")
        self.assertEqual(change_line("000000",6),"100000")
    def test_06_complement(self):
        for p in self.by.values():self.assertEqual(complement(complement(p)),p)
        self.assertEqual(complement(self.by[1]),self.by[2])
    def test_07_reverse(self):
        for p in self.by.values():self.assertEqual(reverse(reverse(p)),p)
        self.assertEqual(reverse(self.by[3]),self.by[4])
    def test_08_swap(self):
        for p in self.by.values():self.assertEqual(swap_trigrams(swap_trigrams(p)),p)
    def test_09_neighbors(self):
        es=[e for e in self.edges if e["relation"]=="single_line_change"]
        self.assertEqual(len(es),192)
        degrees=Counter()
        for e in es:
            degrees.update([e["source"],e["target"]])
            self.assertEqual(sum(a!=b for a,b in zip(self.by[e["source"]],self.by[e["target"]])),1)
            self.assertEqual(change_line(self.by[e["source"]],e["line"]),self.by[e["target"]])
        self.assertEqual(set(degrees.values()),{6})
    def test_10_symmetries(self):
        self.assertEqual(sum(p==reverse(p) for p in self.by.values()),8)
        self.assertEqual(sum(p==complement(p) for p in self.by.values()),0)
    def test_11_codon_bijection(self):
        self.assertEqual({mapping(p) for p in self.by.values()},set(STANDARD))
        for p in self.by.values():self.assertEqual(inverse(mapping(p)),p)
        self.assertEqual(len(experiment(self.by.values())),24)
        self.assertTrue(all(x["unique_codons"]==64 for x in experiment(self.by.values())))
    def test_12_codon_reference(self):
        self.assertEqual({k for k,v in STANDARD.items() if v=="*"},{"UAA","UAG","UGA"})
        self.assertEqual(STANDARD["AUG"],"M")
        self.assertEqual(STANDARD["CCC"],"P")
        self.assertEqual(len(set(STANDARD.values())-{"*"}),20)
    def test_13_source_audit(self):
        a=json.loads((ROOT/"evidence/source_audit.json").read_text())
        self.assertTrue(all(r["verified_git_blob"] for r in a["files"]))
        self.assertEqual(a["line_entries"],384)
        self.assertEqual(a["csv_js_raw_differences"],{"binary":32,"english":26})
        self.assertEqual(a["csv_binary_mismatches_after_normalization"],[])
        self.assertEqual(a["missing_lines"],[])
        self.assertEqual(a["empty_line_fields"],[])
        self.assertEqual(a["base_vs_full_mismatches"],[])
    def test_14_bridge(self):
        rows=json.loads((ROOT/"bridge/taoism_column_46.json").read_text())
        self.assertEqual(len(rows),17)
        self.assertEqual(sum(len(r["candidate_links"]) for r in rows),11)
        self.assertTrue(all(r["status"]=="source_attestation_only" for r in rows))
    def test_15_database(self):
        with sqlite3.connect(ROOT/"forge/iching.sqlite") as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(),[])
            self.assertEqual(c.execute("SELECT COUNT(*) FROM hexagram").fetchone()[0],64)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM relation WHERE relation='single_line_change'").fetchone()[0],192)
            self.assertEqual(c.execute("SELECT typeof(binary) FROM hexagram WHERE hex=2").fetchone()[0],"text")
    def test_16_visuals(self):
        import xml.etree.ElementTree as ET
        for name in ["trigram_matrix.svg","experimental_codon_wheel.svg"]:
            root=ET.parse(ROOT/"visuals"/name).getroot()
            self.assertTrue(root.tag.endswith("svg"))
if __name__=="__main__": unittest.main()
