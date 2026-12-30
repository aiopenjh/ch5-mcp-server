# MCP 실습에서 바이브 코딩에 필요한 것

**첫 공부는 예산 도구 하나로 충분합니다.** 아래 예시를 보고 어느 파일을 확인할지, AI에게 무엇을 요청할지, 답이 맞는지 어떻게 판단할지 직접 말해 보세요. 서버를 켜지 않아도 시작할 수 있습니다.

## 1. 결과를 먼저 예상하기

[budget.py](../src/tools/budget.py)를 열고 `evaluate_budget`을 찾습니다. 지출 목록 `expenses`와 한도 `limit`이 입력입니다.

```json
{
  "expenses": [
    {"name": "호텔", "cost": 120000},
    {"name": "식비", "cost": 60000}
  ],
  "limit": 150000
}
```

**잔액과 초과 여부는 얼마일까요?** 한도만 18만 원으로 바꾸면 두 값이 어떻게 달라질까요?

<details>
<summary>예상 결과와 코드에서 볼 두 줄</summary>

| 한도 | 총비용 | 잔액 | 초과 여부 | 항목 수 |
|---:|---:|---:|---|---:|
| 150,000원 | 180,000원 | −30,000원 | `true` | 2 |
| 180,000원 | 180,000원 | 0원 | `false` | 2 |

- `sum(item.get("cost", 0.0) for item in expenses)`는 각 항목의 `cost`를 더합니다. 키를 `price`로 잘못 보내면 그 항목이 0원으로 계산됩니다.
- `total_cost > limit`에서 `>`는 한도를 넘었을 때만 참입니다. AI가 `>=`로 바꾸면 두 번째 사례에서 틀립니다.

응답에서 확인할 이름은 `total_cost`, `max_budget`, `remaining_budget`, `is_exceeded`, `item_count`입니다.
</details>

## 2. AI에게 범위를 정해 요청하기

첫 연습에서는 아래 문장으로 현재 코드를 읽어 보고, 답을 위 두 사례와 비교합니다.

> `src/tools/budget.py`만 읽어줘. 호텔 12만 원, 식비 6만 원일 때 한도가 15만 원인 경우와 18만 원인 경우를 비교해 줘. 잔액과 초과 여부가 결정되는 코드를 짚어 줘. 파일 수정과 실행은 하지 마.

나중에 수정을 맡길 때는 **변경할 규칙, 유지할 부분, 기대 결과**를 함께 적습니다. 예를 들어 예산 계산을 바꾸더라도 여행 플래너가 쓰는 `evaluate_budget` 이름과 `expenses`, `limit` 입력은 그대로 유지해야 합니다.

## 3. 문제가 생겼을 때 볼 곳

| 증상 | 먼저 볼 파일 | 확인할 한 가지 |
|---|---|---|
| 서버에 연결이 안 됨 | [server.py](../src/server.py) | [실행 명령](../README.md#로컬-실행)과 포트 8001이 맞는가? |
| 서버에 연결했는데 도구가 안 보임 | [tools/__init__.py](../src/tools/__init__.py) | 등록 함수가 호출되고 해당 모듈의 `@mcp.tool()`이 붙어 있는가? |
| 예산 계산이 틀림 | [budget.py](../src/tools/budget.py) | 실제 입력에 `cost`가 있는가? |
| 날씨가 계속 맑음으로 나옴 | [weather.py](../src/tools/weather.py) | 도시를 못 찾거나 조회가 실패해도 `CLEAR`가 나올 수 있다. `error`와 도시 검색 결과를 확인한다. |
| Slack 발송 성공 후에도 승인 대기 중 | [slack.py](../src/tools/slack.py) | `success`는 카드 발송 성공을 뜻한다. 버튼 선택을 받아 계획을 재개하는 일은 여행 플래너가 맡는다. |

날씨 예제의 `[0]`은 시간별 예보의 첫 번째 값을 고릅니다. 현재 시각과 일치하는지 확인하려면 예보 시각을 함께 봐야 합니다. 강수 확률이 **60% 이상**이면 `RAIN`으로 판정합니다.

여기까지 설명할 수 있으면 첫 공부를 마쳐도 됩니다. 데코레이터 내부 원리, 비동기 실행 구조, Slack 카드 JSON 전체는 외울 필요가 없습니다.

## 과제 실행 때만 펼쳐 보기

아래는 [튜터 실습 자료](https://app.notion.com/p/427578ecea3180e09fb6e7eb0956d3e2)의 Postman 4단계입니다. 예시는 예상 동작이며 실제 실행 증빙은 [README 체크리스트](../README.md#제출-전-증빙)에 남깁니다.

<details>
<summary>1단계 · 탭 1에서 SSE 연결 유지하기</summary>

[README](../README.md#로컬-실행)의 명령으로 서버를 실행한 뒤 Postman에서 `GET http://127.0.0.1:8001/sse`를 엽니다. 헤더에 `Accept: text/event-stream`을 지정합니다.

탭 1은 서버 응답이 계속 들어오는 창입니다. 열어 둔 채 `endpoint` 이벤트의 주소를 복사합니다. 상대 경로라면 앞에 `http://127.0.0.1:8001`을 붙입니다. 재연결하면 새 주소를 사용합니다.
</details>

<details>
<summary>2단계 · 탭 2에서 초기화 요청과 완료 알림 보내기</summary>

탭 2에서 복사한 주소로 `POST`합니다. 아래 요청은 모두 `Body → raw → JSON`에서 한 번에 하나씩 보냅니다. 탭 2의 `202 Accepted`는 요청 접수 표시입니다. 처리 결과는 탭 1에서 같은 `id`로 찾습니다.

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {"name": "PostmanClient", "version": "1.0.0"}
  }
}
```

탭 1에서 초기화 응답을 확인한 뒤 같은 주소로 완료 알림을 보냅니다. 알림에는 `id`가 없고 별도 응답을 기다리지 않습니다.

```json
{"jsonrpc": "2.0", "method": "notifications/initialized"}
```
</details>

<details>
<summary>3단계 · 등록된 도구 이름과 필수 입력 확인하기</summary>

```json
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
```

탭 1에서 세 도구의 `name`과 `inputSchema.required`를 [도구 구성 표](../README.md#도구-구성)와 비교합니다.
</details>

<details>
<summary>4단계 A · 외부 요청 없이 예산 계산 확인하기</summary>

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "evaluate_budget",
    "arguments": {
      "expenses": [{"name": "호텔", "cost": 120000}, {"name": "식비", "cost": 60000}],
      "limit": 150000
    }
  }
}
```

탭 1의 `result.structuredContent`와 첫 문제의 예상 결과를 비교합니다.
</details>

<details>
<summary>4단계 B · Open-Meteo에 날씨 요청 보내기</summary>

실행하면 도시명과 조회한 좌표가 Open-Meteo로 전송됩니다.

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "tools/call",
  "params": {"name": "get_weather", "arguments": {"city": "Gangneung"}}
}
```

탭 1에서 `error`가 있는지 먼저 확인하고 `rain_probability`와 `is_rainy`가 60% 기준에 맞는지 비교합니다.
</details>

<details>
<summary>4단계 C · 실제 Slack 채널에 승인 카드 보내기</summary>

발송할 채널을 먼저 확인합니다. Webhook URL은 로컬 `.env`에만 넣고 요청 본문에는 적지 않습니다. 오류 메시지에 URL이 포함될 수 있으므로 캡처 전에 가립니다.

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/call",
  "params": {
    "name": "send_slack_approval",
    "arguments": {
      "task_title": "여행 계획 승인 실습",
      "thread_id": "test_session_postman_001",
      "metadata_fields": {"목적지": "강릉", "예산 한도": "250,000원"},
      "summary_text": "강릉 여행 계획의 승인 카드 발송 실습입니다."
    }
  }
}
```

탭 1의 `success`와 `status_code`를 확인하고 Slack에서 승인·반려 버튼이 있는 카드를 확인합니다. `thread_id`는 승인할 계획을 구분하는 값입니다. Postman 연결에 쓰는 `session_id`와 쓰임이 다릅니다.
</details>
