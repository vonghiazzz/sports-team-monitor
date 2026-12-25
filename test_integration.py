import json, unittest
from integration import enrich
class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.registry=json.dumps({t:{'task':t+'-TEST','authorization':'123'} for t in 'ABCDEFGHIJKLMN'})
        self.body='TEAM=A\nTASK_ID=A-TEST\nAUTHORIZATION=123\nSTATUS=READY\nSHA256='+'a'*64+'\nARTIFACT=libfile_abcd'
    def call(self, body=None, registry=None):
        return enrich(self.body if body is None else body,self.registry if registry is None else registry,'https://example.invalid/receipt','Original')
    def test_valid(self): self.assertIn('Architect',self.call())
    def test_bad_registry(self): self.assertEqual('Original',self.call(registry='bad'))
    def test_duplicate_auth(self): self.assertEqual('Original',self.call(self.body+'\nAUTHORIZATION=123'))
    def test_conflicting_alias(self): self.assertEqual('Original',self.call(self.body+'\nARCHITECT_AUTHORIZATION=456'))
    def test_unrelated(self): self.assertEqual('Original',self.call('hello'))
