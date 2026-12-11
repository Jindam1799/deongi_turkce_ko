# 덩이 터키어 (Deongi Türkçe)

한국 사람을 위한 터키어 단어·문법 게임. 이스탄불에 불시착한 씨앗 덩이와 함께 터키어를 배워요.

> **© 2026 JINDAM LANGUAGE LAB (WONJU). All rights reserved. · 무단 복제·재배포 금지**
> 이 저장소는 무료 사이트 운영을 위해 공개되어 있을 뿐 오픈소스가 아닙니다. 코드·단어 자료·그림·음악을 허락 없이 복제하거나 앱·사이트로 재배포할 수 없습니다. 자세한 내용: [LICENSE](LICENSE)

## 구성 (v1.0)
- **단어:** 첫걸음 319개 (`data/a1.js`), A1–A2 1,136개 (`data/a12.js`), B1–B2 1,576개 (`data/b12.js`) — A1–B2는 토픽 버전 단어를 `tools/convert_topik.py`로 뒤집어 만듦, 검수 목록 `tools/convert_review.md`
- **문법 게임:** 복수 -lar/-ler, 장소 -da/-de, 방향 -a/-e, 의문 mı/mi/mu/mü — 모음조화
- **퀴즈·카드·복습·오늘의 퀴즈·지붕 고양이 미니게임**
- 화면은 한국어만, 배경은 이스탄불

## 음성 (Azure, 맥에서)
```
export AZURE_KEY='…'  AZURE_REGION='koreacentral'
python3 tools/make_audio.py
git add audio && git commit -m "음성" && git push
```
단어나 예문을 바꾸면 `tools/tts_texts.json` 을 새로 만들어야 해요 (Claude에게 부탁).

## 배포
GitHub Pages (main 브랜치, 루트). 새 버전을 올릴 때 `index.html` 의 `?v=` 와 `sw.js` 의 `VERSION` 을 올려요.
