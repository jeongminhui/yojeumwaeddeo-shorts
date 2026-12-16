# 온누리상품권, 왜 17만 원이나 할인해 줄까?

국내 · 2026-12-14 · 26.4초 · 한국어 검토본 v1 · 미게시

[영상](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [콘티](언어/ko-KR/미리보기/grid.jpg) · [대본과 컷별 타이밍](언어/ko-KR/대본/대본_업로드세트.md) · [Leda 연출](언어/ko-KR/내레이션/Leda.json) · [출처](공통/자료기록.md)

디지털 온누리상품권 12월 특별 할인은 12월 31일 23시 30분까지이며 예산 소진 시 조기 종료됩니다. 앱에서 가맹점과 특별 할인 잔여 한도를 먼저 확인하세요.

2026년 12월 10일 00시 30분~31일 23시 30분. 예산 소진 시 종료. 게시 직전 앱 특별 할인 적용 상태 확인. 10만 원 전액이 특별 할인 한도 안인 경우.

현재 가편집 음성은 Supertonic 2 F1. 채널용 Leda 교체 시 저장소 루트에서 다음과 같이 별도 원본을 만든다. 새 녹음에 맞게 frames.json의 문장별 길이와 자막을 조정한다.

```bash
p='쇼츠/021_디지털온누리/언어/ko-KR/내레이션'
python tools/narrate.py "$p/낭독문.txt" "$p/Leda.wav" --direction "$(cat "$p/연출.txt")"
```

[재렌더링 안내](../../tools/dec14/README.md)
