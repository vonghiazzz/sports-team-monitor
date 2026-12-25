import unittest,json
from registry import load_registry
class RegistryTest(unittest.TestCase):
    def setUp(self): self.data={t:{'task':t+'-TEST','authorization':'123'} for t in 'ABCDEFGHIJKLMN'}
    def test_valid(self): self.assertEqual(len(load_registry(json.dumps(self.data))),14)
    def test_missing(self):
        del self.data['A']
        with self.assertRaises(ValueError): load_registry(json.dumps(self.data))
    def test_wrong_task(self):
        self.data['A']['task']='B-TEST'
        with self.assertRaises(ValueError): load_registry(json.dumps(self.data))
    def test_bad_auth(self):
        self.data['A']['authorization']='bad'
        with self.assertRaises(ValueError): load_registry(json.dumps(self.data))
    def test_bad_dependency(self):
        self.data['A']['dependencies']=['Z']
        with self.assertRaises(ValueError): load_registry(json.dumps(self.data))
