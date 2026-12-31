# 공용 FastMCP 서버

여행 예산 정산, 강수 확률 조회, Slack 승인 카드 발송을 제공하는 공용 SSE 서버입니다.

## 로컬 실행

`01-mcp-server` 폴더에서 Python 3.13과 uv를 사용합니다. 처음 설정할 때 `.env`가 없으면 `.env.example`을 복사합니다. 로컬 실습에는 `MCP_HOST=127.0.0.1`, `MCP_PORT=8001`을 사용합니다. Slack 발송에 필요한 `SLACK_WEBHOOK_URL`은 로컬 `.env`에만 입력합니다.

```powershell
uv sync
uv run src/server.py
```

로컬 접속 주소는 `http://127.0.0.1:8001/sse`입니다. [서버 진입점](src/server.py)은 `from tools import register_all_tools`를 사용하므로 위 명령으로 파일을 직접 실행합니다. `MCP_HOST`를 생략하면 실습 원본의 기본값인 `0.0.0.0`으로 모든 네트워크 인터페이스에서 연결을 받습니다. 개인 실습에서는 로컬 주소를 지정해 두세요.

## 도구 구성

[도구 등록 모듈](src/tools/__init__.py)의 `register_all_tools(mcp)`가 세 모듈에 같은 서버 객체를 전달합니다.

| 도구 | 필수 입력 | 확인할 결과 |
|---|---|---|
| [`evaluate_budget`](src/tools/budget.py) | `expenses`, `limit` | 총비용, 한도, 잔액, 초과 여부, 항목 수 |
| [`get_weather`](src/tools/weather.py) | `city` | 도시, 강수 확률, 우천 여부 |
| [`send_slack_approval`](src/tools/slack.py) | `task_title`, `thread_id`, `metadata_fields`, `summary_text` | 승인·반려 버튼이 있는 카드의 발송 결과 |

서버를 시작하면 도구가 등록됩니다. 날씨를 호출하면 Open-Meteo에 요청이 전송되며, Slack 도구를 호출하면 설정된 채널에 실제 카드가 발송됩니다.

## 통신 확인 결과

2026-12-31에 서버를 켜고 curl로 4단계를 확인한 결과입니다. 요청은 `POST`로 보내고, 응답은 1단계에서 열어 둔 `GET /sse` 연결로 돌아옵니다. 그래서 `POST`의 응답은 `202 Accepted`뿐입니다.

| 단계 | 요청 | SSE로 받은 응답 |
|---|---|---|
| 1 | `GET /sse` | `event: endpoint`와 세션 전용 주소 `/messages/?session_id=***` |
| 2 | `initialize` | 프로토콜 `2024-11-05`, 서버 `CommonMCPServer` |
| 2 | `notifications/initialized` | 알림이라 응답 없음 |
| 3 | `tools/list` | `evaluate_budget`, `get_weather`, `send_slack_approval` |
| 4 | `tools/call` 예산 정산 | `{"total_cost": 180000, "max_budget": 150000.0, "remaining_budget": -30000.0, "is_exceeded": true, "item_count": 2}` |
| 4 | `tools/call` 날씨 조회 | `{"city": "강릉시", "condition": "RAIN", "rain_probability": 78.0, "is_rainy": true}` |

전체 응답은 [sse-responses.txt](docs/screenshots/sse-responses.txt)에 있습니다. Slack 카드 발송은 실제 카드가 나가므로 아래 Postman 순서에서 확인합니다.

### Postman으로 확인하기

[요청 파일](docs/postman/ch5-mcp-server.postman_collection.json)을 Postman에서 가져오면 아래 순서의 요청이 만들어져 있습니다.

1. `1. GET /sse`를 보내고 탭을 열어 둡니다. 연결을 끊으면 세션이 사라져 이후 요청이 404가 됩니다.
2. 받은 `session_id` 값을 컬렉션 변수 `session_id`에 넣습니다.
3. `2-1`부터 `4-3`까지 차례로 보내고, 응답은 1번 탭에서 확인합니다. `4-3`은 보낼 때마다 Slack 카드가 한 장 발송됩니다.

## 제출 전 증빙

실행 후 Webhook URL, 세션 ID 등 민감 정보를 가린 캡처를 `docs/screenshots/`에 저장하고 해당 항목 아래에 첨부합니다.

- [x] 서버 기동 로그 ([텍스트](docs/screenshots/server-log.txt))

  ![서버 기동과 4단계 요청 로그](docs/screenshots/server-log.png)

- [ ] Postman `GET /sse` 세션 연결
- [ ] `initialize` 요청과 `notifications/initialized` 알림
- [ ] `tools/list`에서 세 도구 확인
- [ ] `tools/call` 예산 정산 요청과 응답
- [ ] `tools/call` 날씨 조회 요청과 응답
- [ ] `tools/call` Slack 카드 발송 요청과 응답
- [ ] Slack 승인 카드 수신 화면
