# 캐릭터 손그림 쇼츠

[고추참치 김쌈 원본과 소스](026_김쌈.md) · [새 편 시작하기](빠른시작.md) · [화면 글자](화면글자_v1.md)

`character-ink@4`에서는 장면을 편별 코드로 그린다. 공통 도구는 캔버스, 펜, 글꼴, 음향 믹스와 출력, 승인한 원화 대조를 맡는다. 작업 환경은 Python 3.12, [026과 같은 패키지](requirements.txt), FFmpeg와 ffprobe다. 글꼴은 [Gaegu Bold와 Jua Regular](../../롱폼/L06_AI사주/언어/ko-KR/손그림/v1)를 쓴다.

## 완성본 확인

게시 정보 JSON의 경로는 그 JSON이 있는 폴더 기준이다. `film.mp4`, `take.json`과 다섯 WAV가 같은 폴더에 있다. 생략한 음향 트랙도 무음 WAV로 남아 믹스와 대조할 수 있다.

~~~json
{
  "file": "../영상/손그림_v4/film.mp4",
  "title": "확정한 제목",
  "description": "확정한 설명",
  "privacy": "private",
  "style": "handdrawn",
  "cover": "../미리보기/전용표지_v4.jpg",
  "review": "손그림_검수_v4.json"
}
~~~

`META`는 게시 정보 JSON, `REF026`은 [026 공개 v2와 해시가 같은 보관본](../../쇼츠/026_카디비고추참치/언어/ko-KR/손그림/README.md)이다. 첫 명령은 재생 파일과 음향을 검사하고 원화 비교표, 표지 미리보기, 미승인 검수표를 만든다.

~~~sh
python -B tools/handdrawn_v3/gate.py "$META" --prepare "$REF026"
~~~

026과 새 완성본을 끝까지 보고 들은 뒤 검수표 한 칸에 판단의 근거를 실제 장면 번호와 함께 적는다. 실제 검수자의 확인과 승인이 있어야 다음 명령을 통과한다. 게시 승인은 별도다.

~~~sh
python -B tools/handdrawn_v3/gate.py "$META"
~~~

[이전 렌더·검수 안내](../../기획/이전버전/026편별작화전_20261220/tools/handdrawn_v3/README.md.txt)
