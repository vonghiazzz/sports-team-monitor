import unittest
from advisory import explicit_blocker, advisory
class AdvisoryTests(unittest.TestCase):
    def test_blocker(self): self.assertTrue(explicit_blocker('STATUS=READY\nBLOCKER_C=missing'))
    def test_none(self): self.assertFalse(explicit_blocker('BLOCKERS=NONE'))
    def test_consumer(self): self.assertTrue(explicit_blocker('DOWNSTREAM_CONSUMER=BLOCKED_NOT_IDENTIFIED'))
    def test_prompt(self):
        text=advisory({'team':'A','task':'A-example'},{'A':{'dependencies':['B']}},'https://example.invalid')
        self.assertIn('Architect',text); self.assertIn('B',text); self.assertIn('Không cấp quyền',text)
