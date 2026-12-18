# 당근 스탠드: 우리 동네에서 부산까지

새 지도 손그림 모션의 재연 쇼츠. 등장 거래, 메시지 및 UI 도식은 설명을 위한 작화이며 특정 거래 후기가 아니다.

- 대본과 동일한 승인 Leda 원음을 1.0배로 사용했다. 음성·MP4 파일은 이 저장소에 포함하지 않는다.
- 주요 16개 비트, 고정 배경·도형·윤곽·소품·문자를 독립된 코드 레이어로 구현했다. 이미지 전체 떨림·평면 크롭 이동 없음.
- 기준: 4초 전에 동네 인식과 물건의 전국 이동이 대비되며, 결제는 물건을 따라 나가지 않고 구매 확정까지 앱에 남는다. 마지막은 등과 감사 메모.
- 기존 035·036 및 main은 변경하지 않는다.

## 내레이션

당근에 스탠드 하나를 올렸는데, 부산에서 샀어요.
동네를 잘못 찍은 건 아니고요.

‘바로구매’를 켜둔 물건은 만날 약속 대신 결제 알림이 와요.
스탠드는 먼저 부산으로 가고, 돈은 구매가 확정될 때까지 당근에 남아요. 그 결제엔 이용료가 붙어요.

예전엔 당근이 만날 사람을 찾아줬죠. 이젠 안 만나도 거래가 끝나게 해줘요.

건네면서 하던 말 있잖아요. ‘잘 쓰세요.’ 이번엔 상자에 적었어요.

## 출처

- [당근: 바로구매 전국 확대](https://team.daangn.com/company/pr/archive/%EB%8B%B9%EA%B7%BC-%EB%B0%94%EB%A1%9C%EA%B5%AC%EB%A7%A4-%EA%B1%B0%EB%9E%98-%EB%B2%94%EC%9C%84-%EC%A0%84%EA%B5%AD-%ED%99%95%EB%8C%80/)
- [당근: 서비스 도입과 안심결제](https://team.daangn.com/company/pr/archive/%EB%8B%B9%EA%B7%BC-%EC%A4%91%EA%B3%A0%EA%B1%B0%EB%9E%98-%EB%B0%94%EB%A1%9C%EA%B5%AC%EB%A7%A4-%EA%B8%B0%EB%8A%A5-%EB%8F%84%EC%9E%85/)
- [당근 고객센터: 판매금 정산](https://cs.kr.karrotmarket.com/wv/faqs/34297)
- 전국 판매는 바로구매에 등록된 물건에 한한다. 이용료율은 영상에서 특정하지 않는다.

## 재현

Linux에서 librsvg·libcairo·FFmpeg, Python Pillow·NumPy, Noto Sans CJK Bold(한국어 face index 1) 및 [Gaegu Bold](https://github.com/google/fonts/tree/main/ofl/gaegu)를 사용한다. 음성은 technical.json의 해시와 같은 승인본을 별도 경로에 둔다. 출력은 저장소 밖 경로를 지정한다.

```sh
GAEGU_FONT=/path/Gaegu-Bold.ttf RENDER_OUT=/path/danggeun-render python3 -B render.py /path/approved-voice.wav
```

기술 검수값은 technical.json 참조. 최종 전 구간의 사람 청취 기록은 아직 별도로 남기지 않았다.
