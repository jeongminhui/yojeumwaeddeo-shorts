# 렌더 소스 — 006 캪틴큐

005와 같은 엔진(build.py·render.js). overlay.html만 트렌드(노랑) 색과 이 편 그래픽으로 바꿨다.

화면 구성
- 장식(실사 위): `cal`(12.23 마시면 → 12.25 깬다?! 달력, `aAt`·`bAt`·`zAt`), `sold`(한정판 42,000세트 카운터 + 완판 도장 `okAt`), `rum`(1차 럼 원액 + 전량 소진 도장 `stopAt`), `when`(올 크리스마스 ✕ / 내년 1분기 재공급 전망, `w0At`·`w1At`, 이어지는 구간은 `off`)
- 그래픽: `g1` 2015 단종 → 11년 → 2026.10 부활 + 빈 매대(캪틴큐 9,900원 가격표) + '발주 중단' 도장(두 번째 구간 `stopAt`), `g4` A/B 엔딩

## 내레이션
- `src/voice/narration_v1.wav`: `../녹음/내레이션_원본_261210_221840.m4a`에서 말하는 구간 9개를 원래 속도로 잘라(원본 기준 3.75–7.52 / 8.03–9.76 / 10.81–14.11 / 14.86–17.32 / 17.64–20.02 / 21.28–24.08 / 24.32–26.96 / 28.24–30.42 / 30.88–32.18초) 사이를 0.2~0.35초 무음으로 붙인 것. 앞 3.75초 무음과 문장 사이 숨소리가 빠짐. 24.8초
- 자막 시점은 무음 구간과 음절 수 비율로 맞췄다 (소리를 글자로 바꿔 확인하지는 못함)

## 다시 렌더하기
```bash
npm install
mkdir -p src/mixkit/hd && for i in 5143 5145 42151 44579; do curl -L -o src/mixkit/hd/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done
python3 build.py . media && node render.js . build/ov all 4 && python3 build.py . audio && python3 build.py . final ../영상/캪틴큐_쇼츠_v1.mp4
```
