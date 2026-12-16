"""인코딩된 완성본을 음향 기준으로, 편집 음성을 속도·쉼 기준으로 검사한다.

    python3 tools/longform/audio_audit.py 완성.mp4 --format shorts --voice 편집음성.wav --chars 155
    python3 tools/longform/audio_audit.py 롱폼/L03_.../L03_ko-KR_v3.mp4 --voice .../L03_ko-KR_편집음성_v3.wav

쉼은 음악이 깔린 완성본에서 재면 음악이 메워 버리므로 편집 음성에서 잰다(검수 보고서와 같은 방식).
기준값은 tools/audio/profiles/{shorts,long}.json, 계산은 tools/audio/standard.py에 있다.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in (HERE / 'audio', HERE.parent / 'audio', HERE.parent.parent / 'audio'):
    if (cand / 'standard.py').is_file():
        sys.path.insert(0, str(cand))
        break
import standard


def audit(media, fmt='long', chars=None, voice=None, profile=None):
    p = profile or standard.load(fmt)
    det = p['pacing'].get('silence_detect', {})
    m = standard.measure_file(media)
    metrics = dict(lufs=m['lufs'], true_peak_dbtp=m['true_peak_dbtp'], lra=m['lra'],
                   channels=m['channels'], sample_rate_hz=m['sample_rate_hz'], duration=m['duration'])
    source = voice or media
    s = standard.silences(source, det.get('noise_db', -30), det.get('min_sec', 0.2), voice is None)
    if voice is not None:
        metrics.update(silence_ratio=s['ratio'], silence_total=s['total'], gap_count=s['count'],
                       gap_mean=s['mean'], gap_max=s['max'],
                       voice_duration=round(standard.measure_file(voice)['duration'], 3))
        if chars:
            metrics.update(standard.speech_metrics(metrics['voice_duration'], s, chars))
    if chars:
        metrics['chars'] = chars
    r = standard.check(metrics, p, chars)
    return dict(format=p['format'], file=Path(media).name, pacing_source=Path(source).name, **metrics, **r)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('media')
    cli.add_argument('--format', default='long', choices=['shorts', 'long'])
    cli.add_argument('--voice', help='편집 음성 파일(쉼·속도 측정용)')
    cli.add_argument('--chars', type=int, help='낭독문 공백 제외 글자 수')
    cli.add_argument('--json', action='store_true')
    a = cli.parse_args()
    r = audit(a.media, a.format, a.chars, a.voice)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else r)
    sys.exit(0 if r['passed'] else 1)
