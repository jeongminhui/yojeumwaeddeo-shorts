# 머랭롤 쇼츠 — GPT 이미지 프롬프트 & 업로드 문구

## GPT에 요청할 이미지 (총 3장, 모두 정사각형 1:1)

영상 칸 비율이 1080×960이라 정사각형으로 받으면 거의 안 자르고 들어갑니다.
손·글자·로고는 AI 티가 제일 많이 나는 부분이라 전부 빼달라고 넣었어요.

### ① 훅 A — 통째 머랭롤 (0~1.4초)

```
A realistic smartphone photo of a strawberry meringue roll, Korean dessert-cafe style: a log-shaped roll made of crisp, pale golden baked meringue with a cracked, lightly powdered surface, rolled around thick fresh whipped cream and fresh strawberries. It sits on a plain white ceramic plate on a light oak cafe table. 45-degree angle, natural window light from the left, soft real shadows, a few meringue crumbs on the plate, slightly imperfect handmade shape. Looks like a photo a customer took with an iPhone in a cafe: true-to-life colors, subtle sensor grain, not glossy, not CGI, not over-styled. No people, no hands, no text, no logo, no packaging. Square 1:1.
```

### ② 훅 B — 같은 롤, 앞쪽 한 조각 잘린 모습 (1.4~2.8초)

①이 나온 대화창에서 이어서 요청해야 같은 롤로 나옵니다.

```
Edit this exact image: keep the same roll, plate, table, angle and lighting, but cut one thick slice from the front end and tip it onto its side next to the roll so the cross-section faces the camera. The cut face shows a thin crisp meringue shell, a soft white marshmallow-like meringue layer, a spiral of whipped cream and halved strawberries in the center. Add a few fresh meringue flakes and crumbs from the cut. Same realistic iPhone-photo look. No hands, no knife, no text. Square 1:1.
```

### ③ 단면 클로즈업 — "겉은 바삭, 속은 쫀득" (10.7~12.1초)

```
Macro close-up photo of one slice of strawberry meringue roll lying on its side on a white plate, the cross-section facing the camera and filling most of the frame. Clearly visible layers: a thin, cracked, crisp golden meringue shell on the outside; a soft, chewy, marshmallow-like white meringue layer under it; a thick spiral of fresh whipped cream; halved red strawberries in the middle. Small meringue shards and powder on the plate. Soft natural daylight, shallow depth of field, real food texture, shot on a phone, slightly imperfect. No hands, no text, no logo. Square 1:1.
```

> 받은 이미지를 이 대화에 올려주시면 ①②는 0~2.8초 훅 자리에(통째 → 잘린 모습으로 박자에 맞춰 컷 전환),
> ③은 "겉은 바삭, 속은 쫀득" 자리에 넣어서 v3로 다시 뽑을게요.
> AI 이미지가 들어가는 컷엔 화면에 작게 "AI 생성 이미지" 표시를 넣을게요.
> 업로드할 때 YouTube 스튜디오의 **"변형된 콘텐츠(AI 사용)"** 항목은 항상 "아니요"로 둡니다 (2026-12-20 정민희 님 지시 — 실제처럼 보이는 AI 이미지가 들어가도 "예"로 체크하지 않음).

---

## 업로드 문구

**제목**
머랭롤, 왜 떠? 한 조각 만 원인데 5분 만에 200팀 마감

**설명란** (사진 라이선스 표기 때문에 아래 출처는 꼭 넣어주세요)
```
두쫀쿠·찹쌀떡 다음 타자, 머랭롤이 왜 이렇게 뜨는지 25초 정리!
여러분은 만 원 주고 줄 설 건가요? 댓글로 A / B 남겨주세요 👇

자료: 네이버 데이터랩·구글 트렌드 (이데일리 등 언론 보도 기준)

사진 출처
- "Strawberry Pavlova" by Girl Interrupted Eating, CC BY 2.0 — https://www.flickr.com/photos/35468144810@N01/4682282401
- "Toffee Pecan Roulade" by David Blaikie, CC BY 2.0 — https://www.flickr.com/photos/12568962@N00/7864112376
  라이선스: https://creativecommons.org/licenses/by/2.0/ (영상용으로 자르고 색 보정함)
영상·음악·효과음: Mixkit (Mixkit Free License) — 음악 "Cherry on Top" by Michael Ramir C.

#요즘왜떠 #머랭롤 #디저트트렌드 #오픈런 #신상디저트 #편의점신상 #서울디저트
```

**고정 댓글**
신세계 강남점 팝업은 12월 19일까지래요! 드셔보신 분 맛 후기도 남겨주세요 👇
