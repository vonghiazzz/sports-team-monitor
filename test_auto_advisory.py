import unittest
from auto_advisory import notification

class AutoTests(unittest.TestCase):
    def setUp(self):
        self.registry={'A':{'task':'A-TEST','authorization':'123','dependencies':['B']}}
        self.body='TEAM=A\nTASK_ID=A-TEST\nAUTHORIZATION=123\nSTATUS=READY\nSHA256='+'a'*64+'\nARTIFACT=libfile_abcd'
    def call(self, body):
        return notification(body,self.registry,'https://example.invalid/receipt','Original')
    def test_ready(self):
        self.assertIn('Architect',self.call(self.body))
        self.assertIn('Original',self.call(self.body))
    def test_blocked(self):
        self.assertIn('Architect',self.call(self.body+'\nBLOCKER=Missing'))
    def test_wrong_auth(self):
        self.assertEqual('Original',self.call(self.body.replace('123','124')))
    def test_no_evidence(self):
        self.assertEqual('Original',self.call(self.body.split('\nSHA256')[0]))
    def test_unrelated(self):
        self.assertEqual('Original',self.call('hello'))
    def test_no_authority(self):
        self.assertIn('Không cấp quyền',self.call(self.body))
