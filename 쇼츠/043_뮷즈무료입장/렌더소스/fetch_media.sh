#!/usr/bin/env bash
# 043 스틸 자료를 다시 받고 SHA-256을 대조한다(원본은 커밋하지 않음). 렌더소스 폴더에서 실행. 출처·이용 조건은 ../라이선스_출처.md
# 위키미디어가 429(요청 제한)를 내면 1~2분 뒤 다시 실행한다. 받은 파일은 건너뛴다.
set -euo pipefail
mkdir -p src/img; cd src/img
get(){ [ -s "$1" ] || curl -fsSL --retry 4 --retry-delay 6 -A 'research-client/1.0' -o "$1" "$2"; }
wm(){ get "$1" "https://upload.wikimedia.org/wikipedia/commons/thumb/$2/1280px-${2##*/}"; sleep 1; }
wm wm_nmk_2026.jpg '7/70/2026%EB%85%84_3%EC%9B%94_2%EC%9D%BC%EC%97%90_%EC%B0%8D%EC%9D%80_%EA%B5%AD%EB%A6%BD%EC%A4%91%EC%95%99%EB%B0%95%EB%AC%BC%EA%B4%80_%EC%A0%84%EA%B2%BD.jpg'
wm wm_nmk_entrance.jpg '5/56/Entrance_Hall_at_the_National_Museum_of_Korea.jpg'
wm wm_nmk_exterior.jpg '1/13/National_Museum_of_Korea_exterior.jpg'
wm wm_nmk_main.jpg '3/3b/Main_hall_of_the_National_Museum_of_Korea.jpg'
wm wm_nmk_hall.jpg '1/16/Hall-of-National-Museum-of-Korea.jpg'
wm wm_louvre.jpg 'a/a2/Louvre_Courtyard%2C_Looking_West.jpg'
wm wm_vatican.jpg '3/36/Vatican_Museum_in_2021.01.jpg'
get yt_mcRMXkBeMwg_0.jpg https://i.ytimg.com/vi/mcRMXkBeMwg/maxresdefault.jpg
get yt_mcRMXkBeMwg_1.jpg https://i.ytimg.com/vi/mcRMXkBeMwg/maxres1.jpg
get yt_piAaFqc8pM8_3.jpg https://i.ytimg.com/vi/piAaFqc8pM8/maxres3.jpg
get yt_S27BcBUyEDw_0.jpg https://i.ytimg.com/vi/S27BcBUyEDw/maxresdefault.jpg
get goods_najeon.jpg https://www.museumshop.or.kr/center/files/upload/20220818/20220818172608_dhprlyel.jpg
get goods_tiger.jpg https://img.hankyung.com/photo/202601/01.42946549.1.jpg
sha256sum -c <<'SUM'
26d8fdbff5555942d831b1a0d76d7927cc61cde9804648681baf998611175295  goods_najeon.jpg
70995206a8034c73652f80de2051a6684ec5de5714d11e68123078101bb69098  goods_tiger.jpg
df2aad694fb28a4b4b0a9828d75ba0c0cacf25559c196764842dca89c784fc1b  wm_louvre.jpg
8245649dba80b9b6b9ac37c2af21ff92151fcb3aafdeb8c2b710fddb5ba4aec2  wm_nmk_2026.jpg
00ecdedc978f73a80c716a81d657c029a653569f76e7871f0b1c5d426ede1e76  wm_nmk_entrance.jpg
234cfebf0a2b250267c8f8cc6dcd4102616046966e7bda72c00e79b51a3f2d35  wm_nmk_exterior.jpg
762603c0a85b4f29fc843d364c8dd43b5fcbc2629e9522fde6ee9732e54e79d2  wm_nmk_hall.jpg
ef5fea54249599874b483df158a59bb19e6e4a780e2a8231e9209983862e8b08  wm_nmk_main.jpg
ea431c13b9f452d61390b28bb633d3edefe74c50358b3e8462dcbbe3ed92b169  wm_vatican.jpg
96bfe286397469aaecf130b3ccad0b22c8aff20fe1ed27e48093e4a758d03814  yt_S27BcBUyEDw_0.jpg
29aea83b57046a0e858b993851fbc6ad7ed8d4358dcfde135a0bf0358bdcd5a5  yt_mcRMXkBeMwg_0.jpg
df67927465d397f8d29c1922be1ca9f5264fb033f055088eb86fd3ffd16afafe  yt_mcRMXkBeMwg_1.jpg
2d2bc6860f5c1b9e146e66f3a458b75c755dcbe3c46850feb910809ebbe235e2  yt_piAaFqc8pM8_3.jpg
SUM
cd ../..; [ -s src/img/cap_article.png ] || node cap_article.js   # 기사 화면은 다시 찍으면 해시가 달라질 수 있음
# 4B 음악·효과음(Mixkit License, 커밋하지 않음)
mkdir -p src/mixkit/audio; cd src/mixkit/audio
get m983.mp3 https://assets.mixkit.co/music/983/983.mp3
for s in 166 866 1310 1464 1989 1993 2354 2356 2568 2836 3005; do get s$s.mp3 https://assets.mixkit.co/active_storage/sfx/$s/$s-preview.mp3; done
# 음성(src/voice/043_muds_leda_v4.wav)은 비공개 보관본에서 받아 넣는다. SHA-256 dcc592fcd4120bb1f07c3c0ed1fc6ace8eca6a33db4815db270c04bf9616f387
