"""저장소 루트에서 python -B tools/renewal/assemble.py 023 또는 L02."""
import sys
from pathlib import Path
import json
import hashlib
import re
import subprocess as sp

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'dec15'))
from render import process, save
from visual import Stage, W, K, txt, rect, pill, caption, credit

ACCENTS = ['#FFE265', '#97E5FF', '#FFD470', '#ADFFBC']


class Feature(Stage):
    """첫 문장의 사물, 숫자의 기준, 자막을 각기 한 위치에 고정한다."""
    def scene(self, sh, j):
        self.sh, self.j, self.cached = sh, j, {}
        pic = self.src(sh['photo'])
        self.accent = ACCENTS[self.i]
        self.top = 180
        self.hh = 1370
        scale = max(self.w/pic.width, self.hh/pic.height) * 1.10
        self.pic = np.asarray(pic.resize((round(pic.width*scale), round(pic.height*scale)),
                                         Image.Resampling.LANCZOS))
        self.out = Image.new('RGB', (self.w, self.h), '#101217')
        steps = np.interp(np.arange(self.hh), [0, 210, 420, 900, 1110, 1370],
                          [255, 161 if j < len(self.plan['opening']) else 43, 0, 0, 85, 255])
        self.shade = Image.fromarray(np.repeat(steps.astype('uint8')[:, None], self.w, axis=1))

    def chart(self, d, phase):
        cap, num, note = self.sh['info']
        accent = self.accent
        rect(d, (53, 904, 958, 1299), (12, 18, 27, 235), 35)
        txt(d, 104, 970, cap, 45, W, 'lm', width=798)
        if self.i == 0:
            for i, label in enumerate(['북미', '중화권']):
                if i and '중화권' not in num:
                    break
                y = 1056 + i*82
                txt(d, 104, y, label, 43, W, 'lm')
                rect(d, (275, y-16, 718, y+16), '#424850', 10)
                frac = .35 * (phase if (i or '중화권' not in num) else 1)
                rect(d, (275, y-16, 275+max(2, round(frac*443)), y+16), accent, 9)
                txt(d, 900, y, '35%', 56, accent, 'rm')
        else:
            txt(d, 100, 1082, num, 95, accent, 'lm', width=810, sw=1)
            if self.i == 2 or (self.i == 3 and '%' in num):
                ratio = 7.526 if self.i == 2 else 2.411
                for i, f in enumerate((1/ratio, phase)):
                    x = 270
                    y = 1163 + i*32
                    txt(d, 103, y, ('2025년', '2026년')[i], 26, W, 'lm')
                    rect(d, (x, y-9, x+max(4, int(620*f)), y+9), accent if i else W, 6)
        txt(d, 105, 1244, note, 35, '#DEE2E7', 'lm', width=809)

    def frame(self, u, s):
        p = self.pic
        travel = (1-u if self.j % 2 else u)
        z = (1 + .067*travel) / 1.10
        ax = .042 if self.sh['photo'] == 'c00' else .5
        dx = (p.shape[1]*z-self.w)*(ax+.034*(u-.5))
        dy = (p.shape[0]*z-self.hh)*(.5+.055*(.5-u))
        fr = cv2.warpAffine(p, np.float32([[z, 0, -dx], [0, z, -dy]]),
                            (self.w, self.hh), borderMode=cv2.BORDER_REPLICATE)
        self.out.paste(Image.fromarray(fr), (0, self.top))
        self.out.paste('#101217', (0, self.top, self.w, self.top+self.hh), self.shade)
        k = min(9, int((self.sh['end']-self.sh['at'])*u*30)) if self.sh['info'] else 9
        if (s, k) not in self.cached:
            ov = Image.new('RGBA', self.out.size)
            d = ImageDraw.Draw(ov)
            pill(d, 66, 109, '요즘왜떠', K, self.accent, 37, 67, 24)
            txt(d, 930, 140, credit(self.sh['photo']), 33, '#E1E2E7', 'rm')
            if self.j < len(self.plan['opening']):
                for n, t in enumerate(self.plan['opening'][self.j]):
                    txt(d, 63, 256+n*117, t, 85+n*12, self.accent if n else W,
                        'lm', width=879, sw=1)
            else:
                txt(d, 298, 140, self.plan['k'], 34, W, 'lm', width=330)
            if self.sh['info']:
                self.chart(d, 1-(1-k/9)**3)
            caption(d, s, True)
            self.cached[s, k] = []
            for box in [(0, 80, 1080, 477), (0, 900 if self.sh['info'] else 1320, 1080, 1620)]:
                layer = ov.crop(box)
                self.cached[s, k].append((layer.convert('RGB'), box[:2], layer.getchannel('A')))
        for layer, pos, mask in self.cached[s, k]:
            self.out.paste(layer, pos, mask)
        return self.out


def review(dest, movie, version):
    """최종 인코딩된 파일에서만 검사한다. 첫 장면과 실제 음성의 검수 기록을 남긴다."""
    capture = cv2.VideoCapture(str(movie))
    assert capture.isOpened()
    w, h = (int(capture.get(x)) for x in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT))
    assert (w, h) in [(1080, 1920), (1920, 1080)]
    pts = [0, 30, 60, 90, 150, 207]
    tw, th = (207, 368) if h > w else (432, 243)
    nx = 6 if h > w else 3
    strip = Image.new('RGB', (tw*nx, th*(6//nx)))
    for n in range(210):
        ok, frame = capture.read()
        assert ok
        if n in pts:
            j = pts.index(n)
            pic = cv2.resize(frame, (tw, th), interpolation=cv2.INTER_AREA)
            assert pic.std() > 12
            strip.paste(Image.fromarray(pic[:, :, ::-1]), (j%nx*tw, j//nx*th))
    capture.release()
    strip.save(dest/f'미리보기/첫7초_{version}.jpg', quality=93)
    raw = sp.check_output(['ffmpeg','-v','error','-i',str(movie),'-t','7','-vn',
                           '-ac','1','-ar','16000','-f','f32le','-'])
    samples = np.frombuffer(raw, '<f4')[:112000].reshape(7,16000)
    db = np.round(10*np.log10(np.mean(samples**2, axis=1)+1e-10), 1)
    assert db.min() > -48, db
    path = dest/f'편집/검증_{version}.json'
    report = json.loads(path.read_text())
    assert report['sha256'] == hashlib.sha256(movie.read_bytes()).hexdigest()
    report['opening'] = dict(frames=pts, rms_dBFS=db.tolist(), decoded=210)
    save(path, report)
    upload = dest/f'게시/youtube_{version}.json'
    meta = json.loads(upload.read_text(encoding='utf-8'))
    assert meta['sha256'] == report['sha256'] and meta['target'] == 'private'
    meta.update(file='../영상/'+movie.name, privacy=meta['target'], language='ko',
                syntheticMedia=meta['synthetic'], madeForKids=False,
                tags=re.findall(r'#([가-힣A-Za-z0-9]+)', meta['description']),
                channel_id='UCj7OIquSSLtTcwTVxcYHyNw')
    save(upload, meta)


if __name__ == '__main__':
    ep = sys.argv[1]
    edition = 'v3' if ep == 'L02' else 'v2'
    group = '롱폼' if ep == 'L02' else '쇼츠'
    for record in Path(group).glob(f'{ep}_*/언어/ko-KR/게시/youtube_{edition}.json'):
        if json.loads(record.read_text(encoding='utf-8')).get('video_id'):
            raise SystemExit(f'{ep} {edition} 등록본을 보존합니다. 새 버전으로 편집하세요.')
    if ep == 'L02':
        from coffee import edit
        dest, movie = edit()
        review(dest, movie, 'v3')
    else:
        plan = json.loads((HERE/f'{ep}.json').read_text())
        dest = process(ep, version='v2', stage_type=Feature, override=plan)
        review(dest, dest/f'영상/{ep}_ko-KR_v2.mp4', 'v2')
