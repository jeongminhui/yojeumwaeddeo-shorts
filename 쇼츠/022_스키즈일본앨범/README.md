# 스트레이 키즈 앨범, 일본에서 왜 98만 장이나 팔렸을까?

해외 · 2026-12-14 · 25.6초 · 한국어 검토본 v1 · 미게시

[영상](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip) · [콘티](언어/ko-KR/미리보기/grid.jpg) · [대본과 컷별 타이밍](언어/ko-KR/대본/대본_업로드세트.md) · [Leda 연출](언어/ko-KR/내레이션/Leda.json) · [출처](공통/자료기록.md)

일본에서 SUIATSU가 첫 두 주에 978,944장 팔렸습니다. 멤버별 표지와 구매자 이벤트를 통해 판매 장수와 구매 인원이 달라질 수 있는 이유를 살펴봤습니다.

시리얼 응모 대상은 A·B·일반 초회·멤버별 초회 8종. 개인 하이터치 추첨은 두 공연장 합계 10,400명. 12/13 마감한 구조를 분석하며 새 응모 안내는 하지 않는다. 복수 구매 비율과 매출 기여도 미공개.

현재 가편집 음성은 Supertonic 2 F1. 채널용 Leda 교체 시 저장소 루트에서 다음과 같이 별도 원본을 만든다. 새 녹음에 맞게 frames.json의 문장별 길이와 자막을 조정한다.

```bash
p='쇼츠/022_스키즈일본앨범/언어/ko-KR/내레이션'
python tools/narrate.py "$p/낭독문.txt" "$p/Leda.wav" --direction "$(cat "$p/연출.txt")"
```

[재렌더링 안내](../../tools/dec14/README.md)
