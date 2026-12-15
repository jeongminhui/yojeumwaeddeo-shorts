import unittest
from check_visuals import check

class TestShots(unittest.TestCase):
    def setUp(self):
        self.ref=dict(basis='인용 검토',status='해당 편 인용 검토 완료',url='원본',review='검토 문서')
        self.cut=dict(start=0,end=60,kind='실물',line='대사',visual='제품',ids=['P'],credit='작가')
        self.plan=dict(fps=30,frames=60,platform='공통',sources={'P':self.ref},cuts=[self.cut])
    def test_optional_mix(self):
        self.assertEqual(check(self.plan)['실물'],100)
    def test_offsets(self):
        for edits in (dict(start=1),dict(end=61),dict(end=0),dict(ids=[]),dict(credit=''),dict(line='')):
            with self.subTest(edits=edits),self.assertRaises(ValueError):
                check(dict(self.plan,cuts=[dict(self.cut,**edits)]))
    def test_pending_or_fact_only(self):
        for edits in (dict(status='확인 중'),dict(review=''),dict(basis='사실',status='원문 확인')):
            with self.subTest(edits=edits),self.assertRaises(ValueError):
                check(dict(self.plan,sources={'P':dict(self.ref,**edits)}))
    def test_platform(self):
        self.ref.update(basis='쇼츠 리믹스',status='조건 확인')
        with self.assertRaises(ValueError):
            check(self.plan)
        check(dict(self.plan,platform='YouTube Shorts'))
if __name__=='__main__':
    unittest.main()
