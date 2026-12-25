import unittest
from orchestrator import classify, queue, prompt
R={'A':{'task':'A-example','authorization':'123','dependencies':['B']},'B':{'task':'B-example','authorization':'456'}}
BASE='TEAM=A\nTASK_ID=A-example\nAUTHORIZATION=123\nSTATUS=READY\nARTIFACT=libfile_abcd\nSHA256='+ 'a'*64
class Tests(unittest.TestCase):
 def test_ready(self): self.assertEqual(classify(BASE,R)['state'],'REVIEW_REQUIRED')
 def test_not_verified(self): self.assertFalse(classify(BASE,R)['verified'])
 def test_blocked(self): self.assertEqual(classify(BASE.replace('READY','READY_BLOCKED'),R)['state'],'BLOCKED_REVIEW')
 def test_wrong_auth(self): self.assertIsNone(classify(BASE.replace('123','999'),R))
 def test_wrong_task(self): self.assertIsNone(classify(BASE.replace('A-example','A-old'),R))
 def test_wrong_team(self): self.assertIsNone(classify(BASE.replace('TEAM=A','TEAM=B'),R))
 def test_duplicate(self): self.assertIsNone(classify(BASE+'\nSTATUS=PASS',R))
 def test_missing_evidence(self): self.assertEqual(classify(BASE.split('\nARTIFACT')[0],R)['state'],'RECEIPT_ONLY')
 def test_queue(self): self.assertEqual(queue({'A':classify(BASE,R)},R)['A']['dependencies']['B'],'AWAITING_RECEIPT')
 def test_prompt(self): self.assertIn('No implementation',prompt(classify(BASE,R),'https://example.invalid'))
if __name__=='__main__': unittest.main()
