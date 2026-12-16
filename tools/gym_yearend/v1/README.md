# 요즘왜떠 헬스장 연말연초 특별편 v1

2026년 12월 16일 제작한 한국어 롱폼 L06과 쇼츠 029–031의 손그림 장면, 음악, 자막과 출력 설정입니다. 이전 작업과 분리해 보관합니다.

## 재현

Python 3, Pillow, NumPy, FFmpeg(libx264, AAC, loudnorm), [주아](https://github.com/google/fonts/tree/main/ofl/jua)와 [개구쟁이 굵은 글꼴](https://github.com/google/fonts/tree/main/ofl/gaegu)을 사용합니다. 두 글꼴은 SIL OFL입니다. 빈 작업 폴더에 이 디렉터리의 파이썬 및 JSON 파일과 Jua-Regular.ttf, Gaegu-Bold.ttf를 복사합니다. 저장소 루트에서 아래 명령으로 녹음을 복사하고 출력할 수 있습니다.

~~~powershell
$dir = Join-Path $env:TEMP ("gym-" + [Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $dir | Out-Null
Copy-Item -Path "tools/gym_yearend/v1/*.py","tools/gym_yearend/v1/*.json" -Destination $dir
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/1_take01.wav" -Destination (Join-Path $dir "1.wav")
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/2_take01.wav" -Destination (Join-Path $dir "2.wav")
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/3_take01.wav" -Destination (Join-Path $dir "3.wav")
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/4_take01.wav" -Destination (Join-Path $dir "4.wav")
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/5_take01.wav" -Destination (Join-Path $dir "5.wav")
Copy-Item -LiteralPath "롱폼/L06_헬스장/언어/ko-KR/내레이션/6_take01.wav" -Destination (Join-Path $dir "6.wav")
Copy-Item -LiteralPath "쇼츠/029_헬스장24번/언어/ko-KR/내레이션/7_take01.wav" -Destination (Join-Path $dir "7.wav")
Copy-Item -LiteralPath "쇼츠/030_헬스장위험회원/언어/ko-KR/내레이션/8_take01.wav" -Destination (Join-Path $dir "8.wav")
Copy-Item -LiteralPath "쇼츠/031_헬스장복귀보너스/언어/ko-KR/내레이션/9_take01.wav" -Destination (Join-Path $dir "9.wav")
$env:FFMPEG = (Get-Command ffmpeg).Source
$env:INK_FONTS = Read-Host "두 글꼴이 든 폴더의 경로"
Push-Location $dir
python render.py
python covers.py
python check.py 029 030 031 L06
python -c "from align import preview; preview(1)"
Pop-Location
~~~

최종 파일은 새 작업 폴더에 생성됩니다. 원본 WAV를 변경하지 않은 경우 편집 확정본인 plan1.json–plan9.json을 그대로 사용합니다. 렌더 환경과 인코더 버전에 따라 결과 해시가 달라질 수 있습니다.

## 편집과 근거

- 장면과 음성은 lines.json의 1~6번이 롱폼의 여섯 막, 7~9번이 쇼츠 029, 030, 031입니다. [승인 대본, 화면 계산과 출처](../../../롱폼/L06_헬스장/대본/연말연초_헬스장_v1.md)에 실린 예상 시간 대신 편별 SRT와 계획 파일에 실제 시간을 기록했습니다.
- 채널의 [기존 캐릭터](../../../기획/새쇼츠/손그림/캐릭터/README.md)와 선화 코드를 바탕으로 직접 그렸습니다. 달력·출석 내역·대화창과 파티는 연출한 그림입니다. 기사 사진, 실물 앱 캡처, 외부 음악 샘플을 쓰지 않았습니다. 음악과 동작 효과음은 music.py에서 합성합니다.
- 롱폼 1~5막과 쇼츠 3편은 Gemini 3.8 Flash TTS의 Leda입니다. 6막은 기본 모델의 HTTP 429 응답으로 Gemini 3.1 Flash TTS Preview의 같은 Leda를 썼습니다. 기존 녹음의 음색을 유지하기 위해 발화 지시를 함께 사용했습니다. [원음 제작 이력](https://github.com/jeongminhui/leda-voice-automation/tree/d17168dc088d94d3548b7454dafea197c2debeec/gym)을 참조하세요.
- 녹음은 배경음이 섞이지 않은 첫 유효 테이크입니다. 원음의 앞뒤 여백과 쇼츠별 재생 속도는 plan 파일에 기록했습니다. 단어별 시각에서 대본 어절을 맞추고, 표기용 숫자를 바꿔 화면 자막과 SRT에 함께 반영했습니다. 새 녹음에 맞추려면 해당 번호의 WAV 및 [시작 초, 끝 초, 단어] 배열을 담은 같은 번호의 JSON을 작업 폴더에서 교체하고 python align.py 뒤에 번호를 지정합니다.
- 초당 15장을 그려 30fps H.264로 출력합니다. 최종 MP4를 다시 디코딩해 검은 화면, 음량, 오디오 스트림을 확인했습니다. check.py는 인코딩 후 첫 7초와 후반부를 포함한 16개 시점 및 Git 객체 해시를 확인합니다. covers.py는 쇼츠 전용 그림과 인코딩본의 모든 프레임을 비교합니다.
- YouTube는 한국어 검수용 비공개 업로드만 진행합니다. 공개 일정, 타 플랫폼과 고정 댓글은 변경하지 않습니다.

## 새 버전용 글꼴 설정 · 2026-12-16

위 명령은 v1 재현용이다. 수정본은 [공통 글꼴 설정](../../handdrawn_v3/화면글자_v1.md)의 `prepare_pillow_v2.py ink`로 새 작업 폴더를 만들고, 이 폴더의 `ink.py`를 제외한 코드와 계획, 녹음을 연결한다. 원화 기호와 계산 기호를 그대로 그린다.
