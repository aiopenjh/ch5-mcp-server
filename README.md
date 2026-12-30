# 공용 FastMCP 서버

## 로컬 실행

`01-mcp-server` 폴더에서 Python 3.13과 uv를 사용합니다. 처음 설정할 때는 `.env`가 없으면 `.env.example`을 복사해 만듭니다.

```powershell
uv sync
uv run python -m src.server
```

기본 SSE 주소는 `http://127.0.0.1:8001/sse`입니다. 호스트와 포트는 `.env`의 `MCP_HOST`, `MCP_PORT`로 설정합니다.

## 구현할 부분

`src/server.py`에서 `register_all_tools()`로 세 도구를 등록합니다. 입력 인자는 임시 예시이며, 현재 각 도구는 호출 시 `NotImplementedError`를 발생시킵니다.

- `src/tools/budget.py`에서 `evaluate_budget`의 정산 규칙과 응답 형식을 정합니다.
- `src/tools/weather.py`에서 `get_weather`에 Open-Meteo 조회와 예외 처리를 추가합니다.
- `src/tools/slack.py`에서 `send_slack_approval`에 승인·반려 버튼과 발송 처리를 추가합니다. 실제 Webhook URL은 로컬 `.env`의 `SLACK_WEBHOOK_URL`에만 입력합니다.

## 제출 전 증빙

민감 정보를 가린 캡처를 `docs/screenshots/`에 저장하고 아래 항목에 이미지로 첨부합니다.

- [ ] 서버 기동 로그
- [ ] Postman `GET /sse` 세션 연결
- [ ] `initialize` 요청과 `notifications/initialized` 알림
- [ ] `tools/list`에서 세 도구 확인
- [ ] 세 도구 각각의 `tools/call` 요청과 응답
- [ ] Slack 승인 카드 수신 화면
