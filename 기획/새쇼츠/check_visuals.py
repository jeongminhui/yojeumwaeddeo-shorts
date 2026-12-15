"""Inspect shot records, report source mix, and optionally compare video length."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import subprocess

POLICY = json.loads(Path(__file__).with_name('visual_policy.json').read_text(encoding='utf8'))

def check(plan, video=None):
    def require(ok, message):
        if not ok:
            raise ValueError(message)

    fps, frames = plan['fps'], plan['frames']
    require(all(type(i) is int and i>0 for i in (fps,frames)), 'fps·frames는 양의 정수')
    require(plan['platform'] in POLICY['supported_platforms'], '게시 대상 확인')
    totals = Counter()
    cursor = 0
    for i, cut in enumerate(plan['cuts'], 1):
        where = f'{i}번째 컷'
        a, b = cut['start'], cut['end']
        require(type(a) is int and type(b) is int and a == cursor and b > a, where+' 구간 누락·겹침')
        cursor = b
        for key in ('visual','line','kind'):
            require(isinstance(cut.get(key),str) and cut[key].strip(), where+' '+key+' 누락')
        require(cut['kind'] in POLICY['target_percent'], where+' 종류 확인')
        ids = cut['ids']
        require(isinstance(ids,list) and ids, where+' 자료 ID 필요')
        bases = set()
        for key in ids:
            ref = plan['sources'][key]
            basis = ref['basis']
            bases.add(basis)
            require(basis in POLICY['statuses'] and ref['status']==POLICY['statuses'][basis],
                    where+' '+key+' 사용 근거·상태 확인')
            require(ref['url'].strip(), where+' '+key+' 원본 경로 또는 증빙 필요')
            if basis == '쇼츠 리믹스':
                require(plan['platform']==POLICY['remix_platform'], where+' 플랫폼별 자료 교체 필요')
            if basis == '인용 검토':
                require(cut.get('credit','').strip() and ref.get('review','').strip(),
                        where+' 인용 검토 기록과 크레딧 필요')
        if cut['kind'] in ('실물','스톡','생성'):
            require(bases-{'사실'},where+' 시각 자료 이용 근거 필요')
        totals[cut['kind']] += b-a
    require(cursor==frames, '총 프레임 불일치')
    if video:
        meta = json.loads(subprocess.check_output([
            'ffprobe','-v','error','-select_streams','v:0','-count_frames',
            '-show_entries','stream=avg_frame_rate,nb_read_frames','-of','json',str(video)
        ]))['streams'][0]
        require(Fraction(meta['avg_frame_rate'])==fps and int(meta['nb_read_frames'])==frames,
                '영상과 장면표 프레임 수 또는 fps 불일치')
    return {k:round(100*totals[k]/frames,1) for k in POLICY['target_percent']}

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('plan',type=Path)
    cli.add_argument('video',type=Path,nargs='?')
    args=cli.parse_args()
    try:
        ratios=check(json.loads(args.plan.read_text(encoding='utf8')),args.video)
    except (KeyError,ValueError,TypeError,IndexError,AttributeError,subprocess.CalledProcessError) as exc:
        cli.error(str(exc))
    print('실제 화면 비중(%)',ratios)
    print('기획 참고(%)',POLICY['target_percent'])
    print('장면표 확인 완료. 실제 권리와 대사·화면의 일치는 사람이 별도로 검토하세요.')
