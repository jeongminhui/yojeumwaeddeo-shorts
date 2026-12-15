from audit import check_assets,composition
import json,unittest
from pathlib import Path
from credits import root,ver
REPO=Path(__file__).resolve().parents[2]
class DuplicateCheck(unittest.TestCase):
 def test_renamed_zoom(self):
  with self.assertRaises(ValueError):
   check_assets({'023':{'coffee':{'sha256':'p','zoom':1},'new':{'sha256':'p','zoom':2}}})
 def test_cross_episode(self):
  with self.assertRaises(ValueError):check_assets({'023':{'x':{'sha256':'p'}},'L04':{'y':{'sha256':'p'}}})
 def test_grid(self):
  self.assertEqual(2,check_assets({'026':{'one':{'sha256':'p','tile':0},'two':{'sha256':'p','tile':1}}}))
 def test_same_grid_cell(self):
  with self.assertRaises(ValueError):check_assets({'026':{'one':{'sha256':'p','tile':1},'two':{'sha256':'p','tile':1}}})
 def test_cropped_or_re_encoded_original(self):
  # Two crops of one photograph: different files, one master.
  with self.assertRaises(ValueError):
   check_assets({'024':{'c10':{'sha256':'cropA','original_sha256':'master'}},
                 '027':{'c40':{'sha256':'cropB','original_sha256':'master'}}})
 def test_original_preferred_over_processed(self):
  # A re-encode of a photo already used as its original.
  with self.assertRaises(ValueError):
   check_assets({'025':{'c24':{'sha256':'save','original_sha256':'master'}},
                 '023':{'d00':{'sha256':'master'}}})
 def test_same_original_in_one_episode(self):
  with self.assertRaises(ValueError):
   check_assets({'023':{'d00':{'sha256':'a','original_sha256':'same'},
                        'd01':{'sha256':'b','original_sha256':'same'}}})
 def test_grid_cells_of_one_original(self):
  self.assertEqual(3,check_assets({'L03':{'a':{'sha256':'s','original_sha256':'master','tile':1},
                                           'b':{'sha256':'s','original_sha256':'master','tile':2},
                                           'c':{'sha256':'s','original_sha256':'master','tile':3}}}))
 def test_a_new_photo_passes(self):
  self.assertEqual(2,check_assets({'023':{'d00':{'sha256':'a','original_sha256':'one'}},
                                   '024':{'c10':{'sha256':'b','original_sha256':'two'}}}))
class Composition(unittest.TestCase):
 def test_seconds_and_share(self):
  assets={'a':{'license':'https://www.pexels.com/license/'},'b':{'license':'https://creativecommons.org/licenses/by/4.0/'},
          'A0':{'license':'프로젝트 AI 재현'}}
  timeline=dict(duration=4.,shots=[dict(src='a',type='clip',start=0,end=60,at=0.),
                                   dict(src='b',type='photo',start=60,end=90,at=2.),
                                   dict(src='#x',type='motion',start=90,end=105,at=3.),
                                   dict(src='A0',type='photo',start=105,end=120,at=3.5)])
  d=composition(assets,timeline)
  self.assertEqual(d['seconds'],{'clip':2.,'photo':1.,'repro':.5,'graphic':.5})
  self.assertEqual(d['share'],{'clip':50.,'photo':25.,'repro':12.5,'graphic':12.5})
  self.assertEqual(d['real'],75.)
  self.assertEqual(d['repro'],[dict(shot='A0',at=3.5,line='')])
 def test_reproduction_seconds_must_add_up(self):
  with self.assertRaises(AssertionError):
   composition({},dict(duration=2.,shots=[dict(src='#x',type='motion',start=0,end=30)]))
class RepoEpisodes(unittest.TestCase):
 """The committed lists of every episode, checked without decoding the movies."""
 @classmethod
 def setUpClass(cls):
  cls.episodes={}
  for e,home in root.items():
   v=ver(e);lang=REPO/home/'언어/ko-KR'
   cls.episodes[e]=(json.loads((lang/'편집'/f'assets_v{v}.json').read_text()),
                    json.loads((lang/'편집'/f'timeline_v{v}.json').read_text()))
 def test_no_original_is_used_twice(self):
  self.assertEqual(140,check_assets({e:a for e,(a,t) in self.episodes.items()}))
 def test_every_episode_composes(self):
  for e,(a,t) in self.episodes.items():
   d=composition(a,t)
   self.assertEqual(len(a),sum(j['type'] in ('clip','photo') for j in t['shots']),e)
   self.assertAlmostEqual(100.,sum(d['share'].values()),delta=.3,msg=e)
 def test_reproductions_are_listed_with_their_lines(self):
  for e,(a,t) in self.episodes.items():
   for r in composition(a,t)['repro']:self.assertTrue(r['shot'].startswith('A'),(e,r))
if __name__=='__main__':unittest.main()
