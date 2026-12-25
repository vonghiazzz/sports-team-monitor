import unittest
from dashboard import collect, render, handle
from test_orchestrator import R, BASE
class DashboardTests(unittest.TestCase):
 def setUp(self): self.r=collect([{'id':1,'body':BASE}],R)
 def test_dashboard(self): self.assertIn('B: AWAITING_RECEIPT',render('/dashboard',self.r,R,'https://example.invalid'))
 def test_next(self): self.assertIn('no execution authorization',render('/next',self.r,R,''))
 def test_wrong_chat(self): self.assertIsNone(handle({'message':{'chat':{'id':2,'type':'private'},'text':'/dashboard'}},1,self.r,R,''))
 def test_group(self): self.assertIsNone(handle({'message':{'chat':{'id':1,'type':'group'},'text':'/dashboard'}},1,self.r,R,''))
 def test_valid_chat(self): self.assertIn('A: REVIEW_REQUIRED',handle({'message':{'chat':{'id':1,'type':'private'},'text':'/dashboard'}},1,self.r,R,''))
 def test_unknown(self): self.assertIsNone(render('/approve A',self.r,R,''))
 def test_old(self): self.assertEqual(collect([{'id':2,'body':BASE.replace('123','999')}],R),{})
 def test_latest(self): self.assertEqual(collect([{'id':2,'body':BASE.replace('READY','BLOCKED')},{'id':1,'body':BASE}],R)['A']['state'],'BLOCKED_REVIEW')
if __name__=='__main__': unittest.main()
