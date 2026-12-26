import unittest
from dashboard import collect,render
from test_orchestrator import R,BASE
class V4(unittest.TestCase):
 def setUp(self):self.r=collect([{'id':1,'body':BASE}],R)
 def test_distinct(self):self.assertEqual(len({render(c,self.r,R,'') for c in ['/review','/handoff','/priority','/owner','/stalled']}),5)
 def test_evidence(self):self.assertIn('byte chưa xác minh',render('/review',self.r,R,''))
 def test_handoff(self):self.assertIn('HOLD',render('/handoff',self.r,dict(R,A=dict(R['A'],dependencies=['B'])),''))
 def test_priority(self):self.assertIn('P0',render('/priority',self.r,R,''))
 def test_stalled(self):self.assertIn('chưa đủ mốc',render('/stalled',self.r,R,''))
 def test_owner(self):self.assertIn('không suy ra',render('/owner',self.r,R,''))
