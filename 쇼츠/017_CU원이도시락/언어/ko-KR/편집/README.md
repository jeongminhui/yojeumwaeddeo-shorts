# 한국어판 편집 기록

## v3 재생성

이 폴더의 v3 소스를 별도의 빈 작업 폴더에 복사한다. v2의 최종 믹스를 그대로 추출하므로 음성을 다시 생성할 필요가 없다. Bash, Node.js 22 이상, npm, FFmpeg, curl과 sha256sum을 사용한다. 아래 명령은 이 README가 있는 편집 폴더에서 실행한다.

```bash
set -e
work=$(mktemp -d)
cp v3/* "$work/"
cp v2/timeline.json "$work/"
ffmpeg -v error -i ../영상/CU_Woni_Leda_v2.mp4 -map 0:a -c:a copy "$work/mix.m4a"
cd "$work"
npm ci --ignore-scripts
bash prepare.sh
node render.cjs --preview
bash render.sh
ffprobe -v error -show_entries stream=codec_name,duration,nb_frames CU_Woni_ko-KR_v3.mp4
ffmpeg -v error -i CU_Woni_ko-KR_v3.mp4 -map 0:a -c copy -f hash -
```

외부 입력은 사용 조건을 확인한 뒤 준비한다. 원본 URL이 바뀌면 input.sha256과 일치하는 자료를 확보한다. prepare.sh는 이미 있는 원본은 다시 받지 않는다. 출력은 작업 폴더 안에 남는다. 다른 언어판을 편집할 경우 낭독문, 음성, 화면 문구, 자막, 컷 길이를 해당 언어판에 맞춰 수정한다.

## v2 재생성

별도의 빈 폴더에 v2 소스를 복사한다. ../내레이션/CU_Woni_Leda.wav를 작업 폴더에 woni.wav로 복사한다. [원자료](../../../공통/v2_라이선스_출처.md)와 [기존 재현 절차](v2/작업방법.md)를 따른다. m983, s166, s2568, s1133은 같은 저장소의 015편 렌더소스/src/mixkit/audio에 있다. v3의 prepare.sh에 명시된 동일한 Pretendard 글꼴을 쓸 수 있다.

## 파일 구분

완성된 영상과 WAV, SRT, 재현 소스를 유지한다. 소스에서 자동으로 만드는 프레임, 임시 작업용 복사본과 의존성 캐시는 재생성할 수 있다.
