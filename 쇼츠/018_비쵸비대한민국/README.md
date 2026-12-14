# 018 비쵸비 대한민국 · 한국어 v3

**최신 완성본은 v3: 승인된 v1 화면과 원래 내레이션에 배경음악을 추가한 버전이다.** 제작·파일 검수는 완료했으며 YouTube의 일일 업로드 한도로 비공개 업로드를 기다리고 있다. v3 영상 ID나 URL은 아직 발급되지 않았다.

사용자는 v2의 화면·모션과 속도에 피드백한 뒤 원본 [XNAncuFNiKc](https://www.youtube.com/shorts/XNAncuFNiKc)에 음악을 더하는 방향을 제안했고, 최종 편집 판단을 맡겼다. 원본의 안정적인 화면과 전개를 기준으로 v3를 완성했다.

- [최종 MP4](언어/ko-KR/영상/Bichobi_ko-KR_v3.mp4): **33.907초 · 1080×1920 · 30fps**
- 음악: **Cherry on Top — Michael Ramir C. / Mixkit**
- 화면: v1 H.264 영상 스트림을 그대로 복사했다. 원본·최종본의 영상 패킷 SHA-256이 일치한다.
- 내레이션: v1 MP4의 원래 오디오와 타이밍을 유지했다. 이번 v3의 추가 배속 처리는 0회다.
- 믹스: 목소리 아래에 BGM을 더하고 약한 덕킹, 시작·끝 페이드를 적용했다. 최종 AAC는 **−14.03 LUFS / −2.99 dBTP**, 음악은 최종 약 **−23.51 LUFS**다.
- 대본·자막·컷·재생 속도는 v1과 같다.

## 게시 및 재현

| 자료 | 경로 |
|---|---|
| 현재 업로드 세트 | [v3 게시 가이드](언어/ko-KR/게시/v3_업로드가이드.md) |
| 제목·설명·태그·비공개 설정 | [youtube_v3.json](언어/ko-KR/게시/youtube_v3.json) |
| 업로드 시도와 재시도 상태 | [upload_receipt_v3.json](언어/ko-KR/게시/upload_receipt_v3.json) |
| 영상 동일성·음량·디코딩 검수 | [qa_v3.json](언어/ko-KR/게시/qa_v3.json) |
| BGM 추가 코드 | [add_bgm_v3.py](언어/ko-KR/편집/add_bgm_v3.py) |
| 음악 출처·사용 구간·라이선스 | [music_source_v3.json](공통/music_source_v3.json) |
| 승인 대본 | [낭독문_v1.txt](언어/ko-KR/대본/낭독문_v1.txt) |
| v1 화면·자막 소스 | [v1 편집 안내](언어/ko-KR/편집/v1/README.md) |

음악 원본·분리한 음악·중간 믹스 WAV는 `편집/v3/work/`에서 복원한다. Git에는 완성 영상, 원본 내레이션, 편집 코드, 출처·해시·검수·게시 기록을 보존한다.

## 이전 버전

| 버전 | 상태 | 영상 |
|---|---|---|
| v1 | 비공개 업로드 완료 · v3의 화면·목소리 기준 | [YouTube](https://www.youtube.com/shorts/XNAncuFNiKc) · [MP4](언어/ko-KR/영상/Bichobi_ko-KR_v1.mp4) · [게시 기록](언어/ko-KR/게시/v1_업로드가이드.md) |
| v2 | 비공개 업로드 완료 · 디자인·속도 피드백을 받은 중간 버전 | [YouTube](https://www.youtube.com/shorts/dVij_KNNJCU) · [MP4](언어/ko-KR/영상/Bichobi_ko-KR_v2.mp4) · [게시 기록](언어/ko-KR/게시/v2_업로드가이드.md) |

v2의 새로운 Leda 원음, 1.1배속 음성, 화면 소스와 검수 기록은 제작 이력으로 보존한다. 이후 내레이션 속도는 [현행 지침](../../기획/내레이션_목소리.md)을 따른다.
