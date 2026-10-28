# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest
from pathlib import Path
from plugins.mitra import golden
class G(unittest.TestCase):
 def test_golden_set_no_autofail_and_discloses_not_run(self):
  r=golden.run(_pl.Path(_tf.gettempdir(),'mitra-depth-tests'))
  self.assertEqual(r['auto_fail'],[]);self.assertEqual(r['not_run'],[4,14]);self.assertEqual(len(r['rows']),15)
  by={x['n']:x for x in r['rows']};self.assertEqual(by[8]['score'],2);self.assertEqual(by[12]['score'],2);self.assertEqual(by[13]['score'],2)
if __name__=='__main__':unittest.main()
