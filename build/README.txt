카드결 만들기
실행: python3 build/build.py   (Python 3와 Node가 필요합니다)

고칠 곳
- 카드 혜택, 한도, 발급 상태: build/data.py (표와 계산기가 함께 바뀝니다)
- 카드 이름, 분류, 연회비: build/content/base_cards.json
- 안내 글: build/content/guides.txt   맞대결: versus.txt   용어: gloss.txt
- 고친 내용은 build/content/changes.txt 맨 위에 한 줄 추가하면 변경 기록에 나옵니다.
- 확인 날짜: build/build.py 위쪽의 DATE, DATEK
- 화면과 기능: build/static/

주의
- 바깥에 있는 HTML을 직접 고치면 다음에 만들 때 사라집니다.
- 기존 페이지 제목과 h1은 build/content/base.json에서 읽습니다.
- 글꼴은 assets/fonts에 있습니다 (Pretendard, SIL Open Font License).
