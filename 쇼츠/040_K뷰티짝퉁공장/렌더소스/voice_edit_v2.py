#!/usr/bin/env python3
"""v2 내레이션: Leda 두 테이크를 문장 사이 쉼에서 이어 붙이고 긴 쉼만 줄인다(1.0배, 말소리는 자르지 않음).

- take02(run 50710707136 att.2): '아마존 1위 메디큐브 패드,' + v1과 글자가 같은 4~9번째 대사
- take03(run 50712875505 att.2): 새로 바뀐 '중국 업체가 직접 만든다고요? / 실제로 인스타에 이렇게 홍보했는데, / 정품은 전부 국내에서 만들어요.'
  (take03의 '1위'·'QR'은 받아쓰기에서 '인위'·'투월'로 들려 take02 구간을 쓴다)
경계와 지울 구간은 silencedetect 실측 무음 안에서 말끝 0.12초·다음 말 앞 0.08초를 남긴다. 10ms 교차 페이드.
usage: voice_edit_v2.py [workdir]   (생략하면 이 스크립트가 있는 폴더)
"""
import json, os, subprocess, sys

W = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(W, 'src', 'voice')
OUT = os.path.join(V, 'narration_v2.wav')
# (테이크, 시작, 끝, 구간 안에서 지울 쉼들) — 원음 기준 초
PIECES = [
    ('take02', 0.000, 1.751, []),
    ('take03', 2.635, 9.962, []),
    ('take02', 10.323, None, [(17.381, 17.920), (19.968, 20.067), (23.708, 23.937), (26.795, 27.128)]),
]
GAIN = {'take02': 0.0, 'take03': -0.4}  # 두 테이크 통합 음량 차(−14.6 / −14.2 LUFS) 맞춤


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def main():
    src = {k: os.path.join(V, f'leda_{k}_raw.wav') for k in ('take02', 'take03')}
    spans = []  # (take, a, b)
    for take, a, b, cuts in PIECES:
        b = dur(src[take]) if b is None else b
        prev = a
        for c0, c1 in cuts:
            spans.append((take, prev, c0)); prev = c1
        spans.append((take, prev, b))
    idx = {'take02': 0, 'take03': 1}
    chains, t, words = [], 0.0, []
    raw = {k: json.load(open(os.path.join(V, f'leda_{k}_words_raw.json'), encoding='utf-8')) for k in src}
    for k, (take, a, b) in enumerate(spans):
        chains.append(f"[{idx[take]}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume={GAIN[take]}dB[p{k}]")
        off = t - a
        for s, e, w in raw[take]:
            if s >= a - 0.02 and e <= b + 0.05:
                words.append([round(s + off, 3), round(min(e, b) + off, 3), w])
        t += (b - a) - (0.01 if k else 0)
    cur = 'p0'
    for k in range(1, len(spans)):
        chains.append(f"[{cur}][p{k}]acrossfade=d=0.01:c1=tri:c2=tri[x{k}]"); cur = f'x{k}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src['take02'], '-i', src['take03'],
                    '-filter_complex', ';'.join(chains), '-map', f'[{cur}]', '-ar', '48000', '-ac', '1', OUT], check=True)
    json.dump(words, open(os.path.join(V, 'narration_v2_words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(OUT, dur(OUT))


if __name__ == '__main__':
    main()
