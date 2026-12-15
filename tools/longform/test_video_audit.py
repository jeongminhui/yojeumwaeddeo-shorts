from video_audit import audit
import unittest
class TestIntervals(unittest.TestCase):
 def setUp(self):
  self.assets={name:dict(sha256='hash',page='source',lic='license')for name in ['a','b']}
  self.testdata=dict(duration=2,fps=30,shots=[dict(name=f,type='clip',start=30*k,end=30*(k+1),file=f,ins=k,out=k+1)for k,f in enumerate('ab')])
 def result(self):return audit(self.testdata,self.assets)[1]
 def test_adjacent(self):self.assertFalse(self.result())
 def test_clip(self):
  self.testdata['shots'][1]['ins']=.78
  self.assertIn('구간 중복',self.result()[0])
 def test_photo_alias(self):
  for s in self.testdata['shots']:s['type']='photo'
  self.assertIn('사진 재사용',self.result()[0])
 def test_unknown_source(self):
  del self.assets['a']['lic']
  self.assertIn('사용 조건 누락',self.result()[0])
 def test_gap(self):
  self.testdata['shots'][1]['start']+=2
  self.assertIn('컷 경계',self.result()[0])
if __name__=='__main__':unittest.main()
