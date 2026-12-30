# 멀티커넥션 (한국어)

> 🌐 [MULTI_CONNECTION.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/docs/MULTI_CONNECTION.md)의 번역입니다. 영어 원문이 표준이며, 페이지 번역은 경고 수준의 동기화 규칙을 따릅니다.
>
> English: [Multi-Connection](../MULTI_CONNECTION.md)

하나의 서버 프로세스로 여러 CUBRID 데이터베이스를 서빙할 수 있습니다. 모든 도구는 대상을 선택하는 선택적 `connection` 인자를 받으며, 단일 데이터베이스 구성은 그대로 작동합니다.

## 기본 연결

`CUBRID_*` 변수만으로 `default`라는 이름의 단일 연결이 구성됩니다:

```bash
export CUBRID_HOST=localhost
export CUBRID_USER=readonly_user
export CUBRID_PASSWORD=secret
export CUBRID_DATABASE=mydb
```

## 이름 있는 연결

`CUBRID_CONNECTIONS`(쉼표 구분)에 추가 연결 이름을 나열하고, 각각에 `CUBRID_<NAME>_*` 변수를 제공합니다:

```bash
# 기본 연결 (기존과 동일)
export CUBRID_HOST=localhost
export CUBRID_USER=readonly_user
export CUBRID_PASSWORD=secret
export CUBRID_DATABASE=mydb

# 추가 이름 있는 연결들
export CUBRID_CONNECTIONS=reporting,analytics

export CUBRID_REPORTING_HOST=reporting-db
export CUBRID_REPORTING_USER=readonly_user
export CUBRID_REPORTING_PASSWORD=secret
export CUBRID_REPORTING_DATABASE=reports
export CUBRID_REPORTING_MCP_MAX_ROWS=500   # 연결별 선택 튜닝

export CUBRID_ANALYTICS_HOST=analytics-db
export CUBRID_ANALYTICS_USER=readonly_user
export CUBRID_ANALYTICS_PASSWORD=secret
export CUBRID_ANALYTICS_DATABASE=analytics
```

이제 클라이언트 대화에서 *"analytics 데이터베이스에서 … 조회해줘"*라고 하면 모델이 도구에 `connection="analytics"`를 전달합니다.

## 규칙

- 연결 이름은 `[A-Za-z0-9_]+` 형식이며 대소문자를 구분하지 않습니다.
- `default`는 예약된 이름입니다(항상 `CUBRID_*` 기본 변수에서 옴) — `CUBRID_CONNECTIONS`에 넣을 수 없습니다.
- 이름 있는 연결 `<NAME>`의 연결 필드는 `CUBRID_<NAME>_HOST` 등에, 선택 튜닝은 `CUBRID_<NAME>_MCP_*`(전역 것과 같은 접미사)에 둡니다.
- 이름 있는 연결은 기본 변수를 **상속하지 않습니다** — 모든 필드를 각각 지정해야 합니다.
- 알 수 없는 연결을 선택하면 사용 가능한 이름을 안내하는 명확한 오류가 반환됩니다.

## 시작 시 발생하는 오류

서버는 데이터베이스에 연결하기 전에 이 설정을 검증합니다.

목록에 `reporting,REPORTING`을 함께 지정하면
`duplicate connection name 'REPORTING'` 오류가 발생합니다.
같은 이름은 한 번만 지정하세요.

```bash
export CUBRID_CONNECTIONS=reporting
```

`CUBRID_REPORTING_PASSWORD`를 설정하지 않으면
`missing required environment variable: CUBRID_REPORTING_PASSWORD`
오류가 발생하고 서버가 시작되지 않습니다. 기본 연결에 비밀번호가 있어도
이 변수는 별도로 설정해야 합니다. 비밀번호가 없는 일회용 로컬 실습 환경에서만
빈 문자열을 명시적으로 설정하세요. 다른 환경에서는 실제 비밀번호를 사용하세요.

```bash
export CUBRID_REPORTING_PASSWORD=''
```

각 이름 있는 연결에는 공백이 아닌 `HOST`, `USER`, `DATABASE` 값과
정의된 `PASSWORD` 변수가 필요합니다. 포트 기본값은 33000이며,
선택적인 MCP 설정에는 내장 기본값이 적용됩니다.

## 연결별 격리

각 연결은 독립적으로 구성되고 강제됩니다:

| 설정 | 연결별 변수 | 효과 |
|---------|------------------------|------|
| 읽기 전용 | `CUBRID_<NAME>_MCP_READONLY` | 이 연결에만 화이트리스트 강제 |
| 쓰기 모드 | `CUBRID_<NAME>_MCP_WRITE` | 이 연결에만 `execute_write` 옵트인 |
| 감사 로그 | `CUBRID_<NAME>_MCP_AUDIT_LOG` | 이 연결에만 감사 스트림 |
| 출력 제한 | `CUBRID_<NAME>_MCP_MAX_ROWS` / `_MAX_CHARS` / `_MAX_SQL_LENGTH` / `_QUERY_TIMEOUT` / `_CONNECT_TIMEOUT` / `_MAX_ROW_COUNT_TABLES` / `_MAX_INLINE_BINARY_BYTES` | 이 연결에만 튜닝 |

각 연결은 자체 잠금·연결 수명 주기·끊어진 연결 복구를 가지므로, 한 데이터베이스에서 쿼리가 멈춰도 다른 연결을 막지 않습니다.

쓰기 모드 등록의 미묘한 점: 어떤 연결이든 쓰기를 켜면 `execute_write`가 MCP 기능 탐색에 등장하지만, 매 호출은 **대상** 연결의 설정으로 강제됩니다 — 쓰기가 꺼진 연결은 다른 연결이 켜져 있어도 쓰기를 거부합니다. [보안 모델](SECURITY_MODEL.md#layer-2b) 참고.

## 리소스는 기본 연결을 사용합니다

모든 **도구**는 `connection` 인자를 받지만 MCP **리소스**는 받지 않습니다: 리소스 URI에는 연결 선택자가 없으므로 `cubrid://schema`와 `cubrid://schema/{table}`은 항상 `default` 연결을 읽습니다. 이름 있는 연결의 스키마를 보려면 도구(`all_table_names`, `describe_table` 등)를 `connection="<name>"`과 함께 호출하세요.
