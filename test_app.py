import unittest
from app import app, stamp, srt, valid_url, telegram_post
class Tests(unittest.TestCase):
 def test_stamp(self): self.assertEqual(stamp(3661.125),'01:01:01,125')
 def test_srt(self):
  self.assertEqual(srt([{'start':0,'end':2,'text':'مرحبا'},{'start':1,'end':3,'text':'Hello'}]),'1\n00:00:00,000 --> 00:00:02,000\nمرحبا\n\n2\n00:00:02,000 --> 00:00:03,000\nHello\n')
 def test_url(self):
  self.assertTrue(valid_url('https://youtu.be/abc')); self.assertFalse(valid_url('https://youtube.com.evil.test/a'))
 def test_telegram(self):
  self.assertTrue(valid_url('https://t.me/telegram/441'))
  self.assertEqual(telegram_post('https://t.me/telegram/441'),('telegram','441'))
  self.assertEqual(telegram_post('https://t.me/s/telegram/441?single'),('telegram','441'))
  self.assertIsNone(telegram_post('https://t.me/c/1234567890/5'))
  self.assertIsNone(telegram_post('https://t.me/+AbCdEfGhIjK'))
  self.assertIsNone(telegram_post('https://t.me.evil.test/telegram/441'))
 def test_home(self):
  with app.test_client() as c:
   self.assertEqual(c.get('/').status_code,200); self.assertEqual(c.get('/sw.js').status_code,200); self.assertEqual(c.post('/api/jobs',data={}).status_code,400)
 def test_password_gate(self):
  import app as m
  old=m.APP_PASSWORD; m.APP_PASSWORD='s3cret'
  try:
   with m.app.test_client() as c:
    self.assertEqual(c.get('/').status_code,401)
    self.assertEqual(c.get('/api/jobs/x').status_code,401)
    self.assertEqual(c.post('/login',data={'password':'wrong'}).status_code,401)
    self.assertEqual(c.post('/login',data={'password':'s3cret'}).status_code,302)
    self.assertEqual(c.get('/').status_code,200)
  finally: m.APP_PASSWORD=old
 def test_key_format(self):
  import app as m
  self.assertTrue(m.key_ok('gsk_'+'a'*32))
  self.assertFalse(m.key_ok('sk_'+'a'*32))
  self.assertFalse(m.key_ok(''))
 def test_byok_requires_key(self):
  import app as m
  old=(m.SERVER_KEY,m.MAX_JOBS_PER_HOUR); m.SERVER_KEY=''; m.MAX_JOBS_PER_HOUR=50
  try:
   with m.app.test_client() as c:
    c.get('/')
    r=c.post('/api/jobs',data={'mode':'process','url':'https://youtu.be/abc','permission':'on'})
    self.assertEqual(r.status_code,400); self.assertIn(b'Groq API key',r.data)
    r=c.post('/api/jobs',data={'mode':'process','url':'https://youtu.be/abc','permission':'on','key':'gsk_short'})
    self.assertEqual(r.status_code,400); self.assertIn(b'gsk_',r.data)
    r=c.post('/api/key',data={'key':'nope'})
    self.assertEqual(r.status_code,400)
  finally: m.SERVER_KEY,m.MAX_JOBS_PER_HOUR=old
 def test_rate_limit(self):
  import app as m
  old=m.MAX_JOBS_PER_HOUR; m.MAX_JOBS_PER_HOUR=1; m.recent.clear()
  try:
   self.assertTrue(m.allow_job('unit')); self.assertFalse(m.allow_job('unit'))
  finally: m.MAX_JOBS_PER_HOUR=old; m.recent.clear()
