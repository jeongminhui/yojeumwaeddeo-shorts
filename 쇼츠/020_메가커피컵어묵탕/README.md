# 메가커피는 왜 어묵탕까지 팔까?

국내 · 2026-12-14 · 28.5초 · 한국어 검토본 v1 · 미게시

[영상](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) · [콘티](언어/ko-KR/미리보기/grid.jpg) · [대본과 컷별 타이밍](언어/ko-KR/대본/대본_업로드세트.md) · [Leda 연출](언어/ko-KR/내레이션/Leda.json) · [출처](공통/자료기록.md)

메가커피 컵어묵탕은 전국 출시 일주일 만에 18만 개를 넘겼습니다. 커피와 함께 사는 경우를 가정해 한 번에 쓰는 돈이 얼마나 달라지는지 계산했습니다.

1,500원은 예시 가격. 4,800 ÷ 1,500 = 3.2. 실제 평균 객단가나 이익 증가율로 해석하지 않는다.

현재 가편집 음성은 Supertonic 2 F1. 채널용 Leda 교체 시 저장소 루트에서 다음과 같이 별도 원본을 만든다. 새 녹음에 맞게 frames.json의 문장별 길이와 자막을 조정한다.

```bash
p='쇼츠/020_메가커피컵어묵탕/언어/ko-KR/내레이션'
python tools/narrate.py "$p/낭독문.txt" "$p/Leda.wav" --direction "$(cat "$p/연출.txt")"
```

[재렌더링 안내](../../tools/dec14/README.md)
