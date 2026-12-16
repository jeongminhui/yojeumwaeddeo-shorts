# 018 비쵸비 v4 재현과 검수

이 디렉터리에서 Python 3.12와 FFmpeg, ffprobe를 사용한다. [추천 영상 · 1.0배속](../../영상/Bichobi_ko-KR_v4_1x.mp4) · [1.1배속 영상](https://github.com/jeongminhui/yojeumwaeddeo-media/releases/download/legacy-media-20261217/shorts-011-020.zip) · [미리보기](../../미리보기/v4.jpg) · [자료 검토](검토.md)

```sh
python -m pip install -r requirements.txt
python prepare.py
python plan.py
python render.py --preview
python original.py
python ../../../../../../기획/새쇼츠/check_visuals.py original.json Bichobi_ko-KR_v4_1x.mp4
```

<details>
<summary>기존 속도 비교본을 다시 만들 때만 실행</summary>

```sh
python mix.py
python render.py
python ../../../../../../기획/새쇼츠/check_visuals.py shots.json Bichobi_ko-KR_v4.mp4
```

</details>

- prepare.py는 해당 편에서 검토한 외부 자료를 로컬에 받고 [해시](assets.json)를 대조한다. 원본이 바뀌면 재검토한다. 외부 사진과 음원 원본은 Git에서 제외했다.
- [대본](../../대본/v4.txt)과 [Leda 설정](../../내레이션/v4/settings.json)은 [새 녹음 작업](https://github.com/jeongminhui/leda-voice-automation/actions/runs/49282687925)의 입력이다. 원본 raw.wav를 1.10배속으로 보정한 voice.wav를 함께 보관한다. 배경음은 목소리가 나올 때 줄이고 최종 믹스는 -14 LUFS에 맞춘다.
- plan.py에서 [장면표](shots.json)와 [자막](../../자막/v4.srt)을 만든다. 장면별 문구·출처와 프레임 경계는 plan.py에서, 레이아웃·모션은 render.py에서 관리한다. 구간을 바꿀 때는 모션 시작점도 조정한다.
- 1.1배속 비교본 검수는 1080×1920 H.264, 30fps, 935프레임, 31.167초, AAC 스테레오 기준이다. 실측 -14.0 LUFS와 최대 진피크 -3.6 dBTP. [최종본 음성 인식](asr.json)에서 순위, 지명, 매출 증가율, 다섯 봉지와 끝 문장까지 대조했다. ‘비초비’는 음성 인식 표기이며 자막은 제품명 ‘비쵸비’를 쓴다. 자동 인식은 ‘2위가요’로 표기했고 편집 자막은 ‘그런데 2위가…’로 압축했다.
- 첫 화면, 장면 경계, 수치 정착, 포장 전개 중간을 축소해 검수했다. 단면 설명선의 끝점을 초콜릿에 맞추고, 포장 그림과 문구가 겹치지 않도록 간격을 수정했다. 실물 74.8%, 자체 해설 25.2%. 스톡 및 AI 생성 화면은 사용하지 않았다. 실제 기기와 각 앱의 UI는 게시 전 확인한다.

## 원래 속도 검수

[새로운 음성 참고 기준](../../../../../../기획/내레이션_속도_참고.md)을 적용해 191음절, 원음 33.64초(초당 5.68음절)와 보정본 30.59초(초당 6.24음절)를 비교했다. 지명·매출 증가율·포장 디테일을 따라갈 여유가 있는 원속 편집본을 우선한다. 1.1배는 비교용이다. original.py는 원음으로 배경음 덕킹과 믹스를 다시 하고, 프레임 경계와 자막을 원음 시간축으로 환산한다. 배경음은 원래 재생 속도를 유지한다.

- 1080×1920, 30fps, 1,028프레임, 34.267초. -14.0 LUFS, -3.8 dBTP. [원속 영상 음성 인식](asr_1x.json)의 주요 지명과 수치, 마지막 문장, 축소 화면의 주요 컷과 마지막 프레임을 확인했다.
- [원속 장면표](original.json) 실물 74.7%, 해설 25.3%. 원속과 비교본 사이의 비율 차이는 경계 프레임 반올림 때문이다.
