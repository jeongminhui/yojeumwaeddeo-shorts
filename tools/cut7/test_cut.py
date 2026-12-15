from audit import check_assets
import unittest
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
if __name__=='__main__':unittest.main()

