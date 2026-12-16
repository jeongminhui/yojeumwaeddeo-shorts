# 026 · 카디비가 이걸? 고추참치 김쌈 따라 해봄

[손그림 쇼츠](../../../../../기획/새쇼츠/손그림/README.md) · 한국어 · 1080×1920 · 30fps · 27.2초. 창작 캐릭터가 먹방을 보고 김쌈을 따라 만든다. 휴대폰 안에는 음식과 문구를 그렸다. 실존 인물의 얼굴이나 원본 영상·음성은 사용하지 않았다.

## YouTube 게시 이력

| 손그림 버전 | 2026-12-16 확인 | 비고 |
|---|---|---|
| [v2 수정본](https://youtube.com/shorts/zhOybMTSmnU) | 공개 | [Studio](https://studio.youtube.com/video/zhOybMTSmnU/edit)에서 저장 후 확인 |
| [v1 초판](https://youtube.com/shorts/yN-edpbXuX8) | 비공개 | 비교용으로 보존 |

v1에서 그림 번호 40의 시각인 40/15초가 반올림한 경계 2.6667초보다 작아, 다음 장면이 두 프레임 먼저 끼어들었다. v2는 0부터 세는 그림 번호 40~44를 모두 반응 구간으로 처리했다. 휴대폰과 “미국 래퍼 카디비가” 자막은 3.000초에 함께 등장해 4.267초에 끝난다. [한글 자막](026_ko_handdrawn_v2.srt)도 이 구간에 맞췄다.

초판과 비교해 그림 408장 중 0040.png만 바뀌었다. 완성본에 초판의 AAC 트랙을 그대로 복사했다. 업로드한 v2 MP4의 SHA-256은 `ccacd8a9f8370f6b565c75b9012c558bf49e4b7ed3312f26cefac1e81c4c905b`이다.

## 2026-12-16 표지

[카디비가 먹은 고추참치 김쌈](026_tuna.jpg) · 1080×1920. 기존 왜콩 표지를 바탕으로 김과 고추참치, 밥, 마요네즈를 크게 그린 AI 편집 이미지다. 인물 모습은 넣지 않았다. YouTube Studio에서 026_tuna.jpg의 저장 완료를 확인하고 채널 목록에서 새 표지를 대조했다. 공개한 v2 영상과 오디오, 주소는 그대로 유지했다.

## 재현 방법

Python 3.12와 FFmpeg를 사용한다. [Gaegu-Bold.ttf](https://github.com/google/fonts/blob/main/ofl/gaegu/Gaegu-Bold.ttf)와 [Jua-Regular.ttf](https://github.com/google/fonts/blob/main/ofl/jua/Jua-Regular.ttf)를 fonts 폴더에 준비한다. 두 글꼴은 SIL Open Font License를 따른다. 저장소 루트에서 새 출력 폴더로 실행한다.

~~~sh
EP="쇼츠/026_카디비고추참치/언어/ko-KR/손그림"
python -m pip install -r "$EP/requirements.txt"
python "$EP/test_timing.py"
python "$EP/draw.py" fonts work/art
python "$EP/remix.py" work/audio
python 기획/새쇼츠/손그림/render.py work/art work/audio/04_mix.wav work/026_handdrawn.mp4
~~~

[장면과 그림](draw.py) · [전환과 자막](timing.py) · [목소리와 리듬](cues.json) · [반주와 효과음 합성](remix.py)

[기존 Leda 녹음](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-021-030.zip)에서 음정과 강조를 편집하고 두 번의 반응을 넣었다. 01은 내레이션, 02는 음악, 03은 효과음, 04는 완성 믹스다. 다시 렌더하면 WAV에서 AAC를 새로 인코딩하므로 업로드 파일과 해시가 다를 수 있다.

## 취재 근거

먹방의 재료와 순서는 [YTN](https://www.ytn.co.kr/_cs/_ln_0104_202510241457344915_005.html)과 [중앙일보](https://www.joongang.co.kr/article/25376408) 보도를 참고했다. [조선비즈](https://biz.chosun.com/distribution/food/2026/12/14/TUMW5AOKEZBHLK745T7C2PC74A/)와 [매일경제](https://www.mk.co.kr/news/business/12233100)가 인용한 141.1%는 고추참치가 포함된 기타 참치캔의 2026년 1~11월 대미 수출액 증가율이다. 전년 동기와 비교했으며 개별 제품이나 먹방의 효과를 분리한 수치는 아니다.
