import unittest
from telegram_control import poll
class PollTests(unittest.TestCase):
    def run_case(self, chat='1', text='/dashboard', date=100, fail=False):
        calls=[]
        def api(method,args):
            calls.append((method,args))
            if method=='sendMessage': return {'ok':not fail}
            return {'ok':True,'result':[] if 'offset' in args else [{'update_id':7,'message':{'chat':{'id':chat,'type':'private'},'text':text,'date':date}}]}
        if fail:
            with self.assertRaises(RuntimeError): poll(api,'1',{}, {},'https://example.test',100)
        else: poll(api,'1',{}, {},'https://example.test',100)
        return calls
    def test_reply_ack(self):
        c=self.run_case(); self.assertEqual(c[1][0],'sendMessage'); self.assertEqual(c[2][1]['offset'],8)
    def test_wrong_chat(self): self.assertEqual(len(self.run_case(chat='2')),2)
    def test_no_write(self): self.assertEqual(len(self.run_case(text='/approve')),2)
    def test_old(self): self.assertEqual(len(self.run_case(date=-90000)),2)
    def test_failed_send_no_ack(self): self.assertEqual(len(self.run_case(fail=True)),2)
