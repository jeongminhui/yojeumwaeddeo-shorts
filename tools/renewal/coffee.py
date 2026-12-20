"""L02 v3. 원본의 105번 큐부터 시작하고, 계산이 변하는 순간에 장부를 그린다."""
import hashlib
import json
import re
import subprocess as sp
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from render import save
from sound import srt
from visual import txt, pill, rect

INK = '#192426'
PAPER = '#FAF4E6'
MINT = '#77E5BD'
YELLOW = '#FFDA35'
GREEN = '#09634C'
FIRE = '#FE9966'
ROOT = Path('롱폼/L02_저가커피/언어/ko-KR')
SOURCE = ROOT/'영상/L02_Coffee_ko-KR_v2.mp4'
OUTPUT = ROOT/'영상/L02_Coffee_ko-KR_v3.mp4'
TITLE = '1,500원 커피, 딱 20잔 더 팔았더니 이익이 세 배?'
DRAW = {*range(105, 110), *range(211, 215), 216, 217, *range(304, 308),
        311, 312, 504, 505, 506, 512, 513}


def cup(d, x, y, size, color):
    w = size
    d.polygon([(x-.44*w, y-.29*w), (x+.44*w, y-.29*w), (x+.32*w, y+.54*w),
               (x-.32*w, y+.54*w)], fill=color)
    d.line((x-.5*w, y-.41*w, x+.5*w, y-.41*w), fill=color, width=max(2, int(w*.13)))


def card(d, x, name, value, note, color, ratio):
    rect(d, (x, 305, x+786, 711), '#2B393A', 34)
    txt(d, x+58, 388, name, 48, PAPER, 'lm')
    txt(d, x+50, 517, value, 108, color, 'lm', width=677)
    txt(d, x+58, 640, note, 41, PAPER, 'lm', width=670)
    if ratio:
        rect(d, (x+56, 722, x+56+int(ratio*665), 748), color, 10)


def draw(c, u):
    im = Image.new('RGB', (1920, 1080), INK)
    d = ImageDraw.Draw(im)
    k = c['id']
    a = 1-(1-u)**3
    pill(d, 118, 72, '요즘왜떠', INK, YELLOW, 34, 64, 24)
    label = '원두 한 봉지의 이동' if 504 <= k <= 506 else '가상 카페  /  한 잔 1,500원'
    txt(d, 1794, 98, label, 40, MINT, 'rm')
    if k < 200:
        title = '20잔 차이로 이익이 세 배?' if k != 108 else '매출은 9.5% 늘었는데…'
        card(d, 118, '어제', '210잔', '매출 315,000원', PAPER, 210/230)
        if k >= 106:
            card(d, 1016, '오늘', '230잔', '매출 345,000원', MINT, a if k == 106 else 1)
        else:
            for j in range(20):
                cup(d, 1116+(j%10)*65, 432+(j//10)*82, 43, YELLOW if j < round(20*a) else '#526260')
            txt(d, 1409, 634, '딱 20잔 더 팔면?', 54, YELLOW)
        if k >= 107:
            txt(d, 960, 823, '매출 차이  30,000원' if k < 109 else '이익  10,000원   →   30,000원', 55, YELLOW)
    elif k < 300:
        title = '손님이 없어도 나가는 돈' if k < 213 else '200잔까지는 본전을 채우는 중'
        if k == 217:
            title = '201번째 손님이 들어왔습니다'
        count = (0 if k < 213 else round(200*u) if k == 213 else 200)
        for i in range(200):
            cup(d, 148+i%20*50, 334+i//20*50, 33, MINT if i<count else '#485857')
        rect(d, (1183, 310, 1802, 821), PAPER, 38)
        txt(d, 1492, 414, '월세 + 직원 근무비', 45, INK)
        txt(d, 1492, 531, '하루 20만 원' if k >= 212 else '하루 고정비', 75, GREEN)
        d.line((1248, 609, 1737, 609), fill='#CEC7AD', width=4)
        if k == 217:
            cup(d, 1320, 710, 84, GREEN)
            txt(d, 1560, 710, '한 잔 더', 59, INK)
        elif k >= 213:
            txt(d, 1492, 702, f'{count}잔 × 1,000원', 51, INK)
        else:
            txt(d, 1492, 702, '비가 와도 그대로', 43, INK)
    elif k <= 307:
        title = '본전을 넘기고 판 커피는 몇 잔일까요?'
        card(d, 118, '어제   210 − 200', '10잔', '이익 10,000원' if k >= 305 else '한 잔에 1,000원', PAPER, 1/3)
        if k >= 306:
            card(d, 1016, '오늘   230 − 200', '30잔', '이익 30,000원', MINT, a if k == 306 else 1)
        if k == 307:
            txt(d, 960, 825, '한 잔당 비용과 하루 고정비가 같을 때', 43, YELLOW)
    elif k <= 312:
        title = '점심에 직원을 한 명 더 쓰면?'
        card(d, 118, '20잔을 더 팔아 남긴 돈', '+20,000원', '20잔 × 1,000원', MINT, 1)
        card(d, 1016, '추가 인건비', '−20,000원', '두 시간 근무 가정', FIRE, a if k == 311 else 1)
        if k == 312:
            txt(d, 960, 825, '어제와 같은 이익  10,000원', 53, YELLOW)
    elif k < 510:
        title = '거래는 한 번인데 장부는 두 개예요'
        card(d, 118, '카페 장부', '재료비' if k >= 505 else '원두 구입', '점주가 쓴 돈', PAPER, 0)
        card(d, 1016, '본사 장부', '매출' if k >= 506 else '원두 공급', '여기서 조달비와 배송비를 빼야 해요', MINT, 0)
        txt(d, 960, 823, '본사에서 점주에게 원두 한 봉지', 45, YELLOW)
    else:
        title = '한 잔에 드는 돈이 100원 오르면?'
        card(d, 118, '기존   1,500 − 500', '1,000원', '20만 원 ÷ 1,000원 = 200잔', PAPER, 200/223)
        card(d, 1016, '변경   1,500 − 600', '900원', '20만 원 ÷ 900원 ≈ 222.22잔', MINT, a)
        if k == 513:
            txt(d, 960, 825, '222잔이면 아직 200원 부족해요', 48, YELLOW)
    txt(d, 113, 213, title, 78, PAPER, 'lm', width=1660)
    rect(d, (0, 896, 1920, 1080), '#0E1517', 0)
    txt(d, 960, 977, c['caption'], 62, PAPER, width=1690)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def opening_frame(cue):
    # 105번 큐 근처의 가장 조용한 1프레임을 찾아 첫 음절과 직전 문장을 분리한다.
    with wave.open(str(ROOT/'내레이션/ch01.wav')) as wav:
        rate = wav.getframerate()
        assert wav.getsampwidth() == 2
        amp = np.frombuffer(wav.readframes(wav.getnframes()), '<i2').astype(float)
        amp = amp.reshape(-1, wav.getnchannels()).mean(axis=1)
    def energy(n):
        segment = amp[round((n-.5)*rate/30):round((n+.5)*rate/30)]
        return np.mean(segment**2) * (1 + .04*abs(n-cue+2))
    return min(range(cue-6, cue+1), key=energy)


def edit():
    original = json.loads((ROOT/'편집/timeline.json').read_text())
    cues = original['cues'][4:]
    assert cues[0]['id'] == 105 and cues[-1]['id'] == 613
    start = opening_frame(cues[0]['frame'])
    count = round(original['duration']*30) - start
    cues[0]['frames'] += cues[0]['frame']-start
    cues[0]['frame'] = start
    chapters = original['chapters']
    chapters[0]['in'] = start/30
    for row in chapters:
        row['time'] = max(0, round(row['time'] - start/30, 4))
    movie = cv2.VideoCapture(str(SOURCE))
    assert movie.isOpened() and int(movie.get(cv2.CAP_PROP_FRAME_COUNT)) == count+start
    for _ in range(start):
        assert movie.grab()
    args = ['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',
            '1920x1080','-framerate','30','-i','-','-ss',str(start/30),'-i',str(SOURCE),
            '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','2070k','-bufsize','3900k',
            '-g','90','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-af','afade=t=in:d=0.018','-c:a','aac','-ar','48000','-b:a','160k',
            '-movflags','+faststart',str(OUTPUT)]
    enc = sp.Popen(args, stdin=sp.PIPE)
    sheet = Image.new('RGB', (320*4, 180*4), INK)
    samples = [105,106,109,112,206,213,217,305,307,312,404,416,506,513,610,613]
    caps = []
    pos = 0
    for c in cues:
        c['frame'] -= start
        assert pos == c['frame']
        c['start'] = pos/30
        ident = c['id']
        print(ident, c['start'], flush=True)
        if ident in DRAW:
            c.update(mode='장부', clip='자체 그래픽', offset=0)
        end = (pos+c['frames'])/30 - .03 - (1.05 if ident == 613 else 0)
        caps.append(dict(at=pos/30, end=end, text=c['caption']))
        prev = None
        for n in range(c['frames']):
            assert movie.grab()
            if ident in DRAW:
                step = min(n, c['frames']-1 if ident == 213 else 17)
                if step != prev:
                    img = draw(c, step/(c['frames']-1 if ident == 213 else 17))
                    buf = img.tobytes()
                    prev = step
            else:
                ok, img = movie.retrieve()
                assert ok
                buf = img.tobytes()
            if n == c['frames']//2 and ident in samples:
                j = samples.index(ident)
                tile = cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)
                sheet.paste(Image.fromarray(tile[:, :, ::-1]), (j%4*320, j//4*180))
            enc.stdin.write(buf)
            pos += 1
    movie.release()
    enc.stdin.close()
    assert enc.wait() == 0 and pos == count
    sheet.save(ROOT/'미리보기/storyboard_v3.jpg', quality=94)
    save(ROOT/'편집/timeline_v3.json', dict(duration=count/30, source_start=start, fps=30, cues=cues, chapters=chapters))
    save(ROOT/'자막/L02_ko-KR_v3.srt', srt(caps))
    save(ROOT/'대본/본편_v3.md', '# '+TITLE+'\n\n'+'\n\n'.join(c['caption'] for c in cues))
    probe = json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,avg_frame_rate,duration,sample_rate,nb_frames:format=size,duration',
        '-of','json',str(OUTPUT)]))
    v, a = probe['streams']
    assert v['codec_name']=='h264' and v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==count
    assert a['codec_name']=='aac' and abs(float(v['duration'])-float(a['duration']))<.1
    assert int(probe['format']['size']) < 96_000_000
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(OUTPUT),'-f','null','-'],check=True)
    probe['sha256'] = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    save(ROOT/'편집/검증_v3.json',probe)
    copy = (ROOT/'게시/유튜브.md').read_text()
    desc = copy.split('## 설명란')[1].split('## 고정 댓글')[0].strip()
    desc = re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)', r'\1 \2', desc)
    marks = iter(chapters)
    def chapter(_):
        t = int(next(marks)['time'])
        return f'{t//60:02}:{t%60:02}'
    desc = re.sub(r'^\d\d:\d\d', chapter, desc, flags=re.M)
    comment = copy.split('## 고정 댓글')[1].split('## 작업 상태')[0].strip()
    save(ROOT/'게시/youtube_v3.json',dict(title=TITLE,description=desc,comment=comment,
         target='private',locale='ko-KR',synthetic=False,status='렌더 완료',video_id=None,sha256=probe['sha256']))
    return ROOT, OUTPUT
