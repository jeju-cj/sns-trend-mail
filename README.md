# sns-trend-mail

메일에 넣는 카드뉴스 첫 화면 이미지.

- daily-trend.jpg: 제주 SNS 카드뉴스 (매일)
- sns-trend.jpg: 식품 트렌드 카드뉴스 (월·목)

카드뉴스 갱신 직후 Claude 예약 작업이 tools/render.py로 직접 만들어 올린다. state.json에 각 이미지가 어느 갱신본(updated)인지 기록한다.
