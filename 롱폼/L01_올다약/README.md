# L01 · 크림 사러 왜 약국에 갈까?

외국인 여행자가 크림 하나를 사러 길 건너 한국 약국까지 찾아간 이유를 결제 기록, 후기와 유통 사례로 따라간다. 채널 첫 롱폼의 엔딩 수정본이며 014 올다약 쇼츠와 연결되는 해외 편이다.

| 버전 | 작업 |
| --- | --- |
| v1 · 2026-12-13 | 5분 17초 검토본. 원본 MP4, 썸네일, 자막 세 언어, 장별 음성은 당시 게시 자료에 보관. |
| v2 · 2026-12-15 | 5분 23초 검토본. 4분 56초부터 도입의 여행자로 돌아가, 약국 간판이 그 여행자에게 어떤 의미였는지를 보여 준다. 영상·한국어 추가 녹음·자막 세 언어·엔딩 렌더 소스를 이 폴더에서 관리한다. |

[본편 v2](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/l01.zip) · [업로드 가이드](업로드가이드.md) · [마지막 네 문장](언어/ko-KR/대본/ending.json) · [수정 엔딩 음성](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/l01.zip)

## 마지막 장면

첫 장면의 길 건너 약국을 다시 보여 준다. 제품명, 구매 후기, 외국어 응대를 한꺼번에 요약하는 대신, 낯선 여행지에서 자기 말로 질문할 수 있는 곳이 주는 안도감을 한 사람의 선택으로 보여 준다. 간판이 켜진 뒤 약 1초 동안 같은 화면을 유지한다. 장면과 인물은 도입에서 설정한 가상의 예시다. 외국어 응대를 약국 선택의 한 요인으로 제시한 자료는 [와우패스의 후기 분석](https://blog.orangesquare.kr/tourist-pharmacy-shopping-repair-cream)이다.

## 다시 편집하기

기존 본편 영상과 게시자료 ZIP의 SRT 세 개를 준비한다. 원본은 [요즘왜떠_올다약.mp4](https://chatgpt.com/library?file_id=libfile_fde3_f-90a1b030b9a48191845c9c40291f8759_46c79b4347d08191adf0ae66a8112608&account_id=personal), 자막은 [요즘왜떠_올다약_게시자료.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-078b6418414c81919c432f938710c088_46c79b4347d08191adf0ae66a8112608&account_id=personal)에 있다. v2 렌더 소스는 이 보존본을 입력으로 받는다.

Python, NumPy, SciPy, Pillow, FFmpeg, Noto Sans CJK 글꼴이 필요하다. 엔딩 음성을 다시 생성할 때 Supertonic 3 모델과 Python 패키지가 추가로 필요하다. F2 프리셋을 사용했으며, 원본과 같은 짧은 문장을 프리셋별로 비교해 가장 가까운 음색을 골랐다. 생성한 음성의 재생 배속은 1.0이다.

이 디렉터리에서 실행한다. 첫 명령은 음성을 다시 합성할 때 쓰며, 검토본의 정확한 음성으로 다시 렌더하려면 두 번째 명령만 실행한다.

```bash
python 렌더소스/synthesize.py /path/to/supertonic3 /path/to/ending-takes
python 렌더소스/render.py /path/to/original.mp4 /path/to/original-subtitles 언어/ko-KR/내레이션/takes
```
