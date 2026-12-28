import tempfile,unittest
from pathlib import Path
from build_public import build
from engine import WHEEL,GATE_CENTER,CHANNELS,map_longitude,midpoint,fixture_points,midpoint_matrix
class PublicTests(unittest.TestCase):
    def test_public_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=build(Path(tmp)/'test.sqlite3')
            self.assertEqual(r['counts'],{'gate':64,'line':384,'channel':36,'taoism_cell':17,'candidate_trigram':11,'candidate_gate':176,'source':5})
            self.assertEqual(r['integrity_check'],'ok')
    def test_wheel(self):self.assertEqual(set(WHEEL),set(range(1,65)))
    def test_bodygraph(self):self.assertEqual(len(set(GATE_CENTER.values())),9);self.assertEqual(len(CHANNELS),36)
    def test_color(self):self.assertEqual({map_longitude(i/10)['color'] for i in range(3600)},set(range(1,7)))
    def test_ambiguity(self):self.assertEqual(midpoint(0,180),midpoint(180,0));self.assertEqual(midpoint(0,180)['alternatives'],[90,270])
    def test_fixture(self):
        _,p=fixture_points();self.assertEqual(len(p),26);self.assertTrue(all(x['gate']==x['reference_gate'] for x in p));self.assertEqual(sum(x['line']==x['reference_line'] for x in p),25)
        self.assertEqual(len(midpoint_matrix(p)['pairs']),325)
if __name__=='__main__':unittest.main()
