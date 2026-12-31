<!-- CUBRID-LAB-ICON:START -->
<p align="center">
  <a href="https://github.com/cubrid-lab/brand"><img src="https://raw.githubusercontent.com/cubrid-lab/brand/e55990a6a0b2c3b0d133985951d41e42b62a8588/dist/icons/cubrid-mcp-server.svg" alt="cubrid-mcp-server icon (CUBRID Lab brand repository)" width="120"></a>
</p>
<!-- CUBRID-LAB-ICON:END -->

# cubrid-mcp-server (한국어)

> 🌐 Translated from [README.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/README.md) — 한국어 README 번역 동기화는 **필수**입니다: README.md가 바뀌면 같은 PR에서 이 파일도 업데이트하세요 (`translation-sync` CI 검사, 예외는 유지보수자가 승인한 `translations-deferred` 라벨과 후속 작업 기록이 필요). English is canonical.


[CUBRID](https://www.cubrid.org/) 데이터베이스를 위한 [Model Context Protocol](https://modelcontextprotocol.io) 서버. LLM 클라이언트가 순수 Python 드라이버 [pycubrid](https://pypi.org/project/pycubrid/)를 통해 스키마를 안전하게 조회하고 **읽기 전용** 쿼리를 실행할 수 있습니다.

[![2026 Open Source Developer Contest - Bronze Award](https://img.shields.io/badge/2026_Open_Source_Developer_Contest-Bronze_Award-93602F?style=flat)](https://www.oss.kr/pages/10/4716)

2026 오픈소스 개발자대회에서 동상을 수상한 CUBRID Lab Python 생태계의 구성 프로젝트입니다.

<img src="https://raw.githubusercontent.com/cubrid-lab/cubrid-mcp-server/main/docs/demo.gif" alt="터미널 녹화: MCP 클라이언트가 도구 목록을 확인하고 all_table_names를 호출하며, execute_query가 DROP TABLE을 거부함" width="100%"/>

<sub>실제 MCP stdio 세션의 터미널 녹화입니다(<code>demos/mcp_demo.py</code>, <code>demos/record_demo.sh</code>로 녹화).</sub>

## 여기서 시작하세요

CUBRID나 MCP가 처음이라면 [빠른 시작 가이드](ko/quickstart.md)를 따라 하세요. 일회용 로컬 CUBRID
실습 환경을 시작하고, 예제 테이블과 읽기 전용 전용 계정을 준비하고, MCP 클라이언트 하나(짧은 Python
스크립트)를 연결해 첫 쿼리를 실행합니다. 각 결과의 의미와 정리 방법도 보여 줍니다. 아래 섹션은 설정,
도구, 클라이언트 구성의 레퍼런스입니다.

## 기능

| 도구 | 설명 |
|------|------|
| `all_table_names` | 데이터베이스의 모든 사용자 테이블 목록 |
| `filter_table_names` | 테이블 이름 부분 문자열 검색 |
| `schema_definitions` | 컬럼 타입, NULL 허용 여부, 기본값, 기본 키 정보 |
| `describe_table` | 컬럼·기본 키·인덱스를 한 번에 조회 |
| `list_indexes` | 테이블의 인덱스 (키 컬럼 및 플래그 포함) |
| `explain_query` | `SELECT`/`WITH` 실행 계획 (CUBRID `SHOW TRACE`) |
| `table_row_counts` | 한 개 이상 테이블의 `COUNT(*)` |
| `list_serials` | CUBRID `SERIAL` 시퀀스 (현재값 및 범위) |
| `list_class_hierarchy` | CUBRID `CLASS` 상속 관계 |
| `execute_query` | 읽기 전용 SQL 실행 (출력 자동 잘림) |
| `health_check` | 데이터베이스 연결 상태 확인 |
| `execute_write` | 단일 `INSERT`/`UPDATE`/`DELETE`를 원자적 트랜잭션으로 실행 (**옵트인 쓰기 모드 활성화 시에만 등록**) |

MCP 클라이언트에는 `execute_write`를 제외한 모든 도구가 읽기 전용(`readOnlyHint: true`)으로 표시됩니다. `execute_write`는 행을 수정하거나 삭제할 수 있습니다(`readOnlyHint: false`, `destructiveHint: true`).

### 리소스 (Resources)

스키마 메타데이터는 읽기 전용 [MCP Resources](https://modelcontextprotocol.io/docs/concepts/resources)로도 노출됩니다. 리소스는 도구와 동일한 읽기 전용 카탈로그 쿼리를 재사용하므로 데이터 접근 범위는 늘어나지 않습니다.

| 리소스 URI | MIME 타입 | 설명 |
|--------------|-----------|------|
| `cubrid://agent-guide` | `text/markdown` | CUBRID 에이전트 가이드: 구문·타입·성능 |
| `cubrid://guide/*` | `text/markdown` | 4개 주제별 가이드: sql-dialect, types, performance, collections |
| `cubrid://schema` | `application/json` | 전체 스키마 인덱스 (모든 사용자 테이블과 개별 리소스 URI) |
| `cubrid://schema/{table}` | `application/json` | 테이블별 메타데이터 (컬럼, 기본 키, 인덱스) — `describe_table`과 동일 |

스키마 리소스는 항상 `default` 연결을 읽습니다([멀티커넥션](ko/MULTI_CONNECTION.md) 참고). 가이드는 정적 Markdown입니다.

### 프롬프트 (Prompts, 9개)

일반적인 조회 작업을 안내하는 **MCP 프롬프트 템플릿**도 제공합니다. 프롬프트는 **안내 전용**입니다 — 어떤 읽기 전용 도구를 어떤 순서로 호출할지 알려줄 뿐, 데이터베이스에 접근하거나 SQL을 실행하지 않으며, 전달된 인자는 신뢰할 수 없는 데이터로 취급됩니다.

| 프롬프트 | 인자 | 설명 |
|--------|------|------|
| `summarize_table` | `table` | 테이블 설명 후 제한된 읽기 전용 쿼리로 샘플 조회 |
| `explain_query` | `sql` | `SELECT`/`WITH` 실행 계획 해석 |
| `inspect_schema` | (없음) | 읽기 전용 도구들로 전체 스키마 개요 작성 |
| `find_index_candidates` | `table` | 테이블의 인덱스 커버리지 검토 |
| `optimize_query` | `sql` | 실행계획 분석 및 인덱스 제안 |
| `migrate_from_mysql` | `sql` | **지원 중단 예정**, 이후 릴리스에서 제거됩니다. 대신 `write_cubrid_sql`에 원하는 동작을 설명하세요. MySQL 구문 변환 |
| `explore_unknown_db` | (없음) | 처음 보는 DB 체계적 탐색 |
| `safe_data_analysis` | `question` | 읽기 전용 데이터 분석 |
| `write_cubrid_sql` | `natural_language` | 자연어 → CUBRID SQL 생성 |

## 빠른 시작

아래 값은 여러분의 데이터베이스와 계정을 위한 자리 표시자입니다.
[빠른 시작 가이드](ko/quickstart.md)는 준비된 실습 환경에서 [SECURITY.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/SECURITY.md)의 계정
`mcp_reader`로 같은 설정을 단계별로 안내합니다.

### 요구 사항

- Python 3.11 이상.
- 접속 가능한 CUBRID 10.2–11.4 브로커(기본 포트 33000). 이 패키지를 설치해도
  CUBRID는 설치되지 않습니다. 빠른 시작
  [1단계](ko/quickstart.md#step-1-start-a-disposable-cubrid-lab)에서 일회용
  서버를 시작할 수 있습니다.
- `uvx`를 쓰려면 [uv](https://docs.astral.sh/uv/), `pipx run`을 쓰려면
  [pipx](https://pipx.pypa.io/stable/).

### 설정

필수 환경 변수:

```bash
export CUBRID_HOST=localhost
export CUBRID_PORT=33000        # 선택, 기본값: 33000
export CUBRID_USER=readonly_user   # SELECT 권한만 가진 CUBRID 사용자 (보안 참고)
export CUBRID_PASSWORD=secret
export CUBRID_DATABASE=mydb
```

선택 설정:

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `CUBRID_MCP_READONLY` | `1` | 읽기 전용 SQL 화이트리스트 강제. `0`은 화이트리스트만 완화하며, `execute_query`는 여전히 쓰기·DDL·트랜잭션 제어, `CALL`, `EVALUATE`, `KILL` 문장을 거부합니다(`execute_write` 사용) |
| `CUBRID_MCP_MAX_CHARS` | `4000` | 쿼리 출력 최대 글자 수 |
| `CUBRID_MCP_MAX_ROWS` | `1000` | `execute_query` 최대 행 수 (초과 시 잘림) |
| `CUBRID_MCP_MAX_SQL_LENGTH` | `65536` | 제출 가능한 SQL 최대 길이 (글자 수) |
| `CUBRID_MCP_QUERY_TIMEOUT` | `30` | 문장별 소켓 읽기 타임아웃 (초). 서버가 이 시간 내에 데이터를 보내지 않으면 쿼리가 중단되고 연결이 재설정됩니다. 서버 측 문장 타임아웃이 아닙니다. |
| `CUBRID_MCP_CONNECT_TIMEOUT` | `10` | CUBRID 브로커 연결 타임아웃 (초, 양수). 느리거나 먼 브로커에는 늘리세요. |
| `CUBRID_MCP_MAX_ROW_COUNT_TABLES` | `50` | `table_row_counts`가 한 번에 카운트하는 최대 테이블 수: 인자 없는 호출은 처음 N개 사용자 테이블을 카운트하고, 이보다 긴 명시적 리스트는 거부됩니다 |
| `CUBRID_MCP_MAX_INLINE_BINARY_BYTES` | `256` | 이 바이트 수 이하의 바이너리 값은 base64로 반환되고, 더 크면 `<binary N bytes>`로 요약됩니다. `0`이면 비어 있지 않은 모든 바이너리 값을 요약합니다. |
| `CUBRID_MCP_AUDIT_LOG` | `0` | 옵트인 감사 로그. 활성화 시 실행된 문장마다 민감정보가 제거된(redaction-safe) JSON 기록을 **stderr**에 출력 (연결별 적용: `CUBRID_<NAME>_MCP_AUDIT_LOG`) |
| `CUBRID_MCP_WRITE` | `0` | 옵트인 쓰기 모드. `1`로 설정하면 단일 DML용 `execute_write` 도구가 등록됩니다 (연결별 적용: `CUBRID_<NAME>_MCP_WRITE`). 기본은 꺼짐 |

### 다중 연결

기본적으로 `CUBRID_*` 변수만으로 `default`라는 이름의 단일 연결이 구성됩니다. `CUBRID_CONNECTIONS`(쉼표 구분)에 추가 연결 이름을 나열하고 각각 `CUBRID_<NAME>_*` 변수를 제공하면 하나의 프로세스에서 여러 CUBRID 데이터베이스를 서빙할 수 있습니다. 모든 도구는 선택적 `connection` 인자를 받으며, 생략하면 `default` 연결을 사용하므로 기존 설정은 그대로 유지됩니다.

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

참고: 연결 이름은 `[A-Za-z0-9_]+` 형식이며 대소문자를 구분하지 않습니다. `default`는 예약된 이름입니다. 이름 있는 연결은 기본 변수를 상속하지 않으므로 모든 필드를 지정해야 합니다. 연결별로 읽기 전용 강제가 독립적으로 적용됩니다.

### 실행

데이터베이스 없이 설치를 확인하려면:

```bash
cubrid-mcp-server --help
cubrid-mcp-server --version
```

두 플래그는 종료 코드 0으로 stderr에 출력하며, `CUBRID_*`를 읽거나 MCP 루프를 시작하지 않습니다.

PyPI에서 [`uvx`](https://docs.astral.sh/uv/guides/tools/)로 바로 실행:

```bash
uvx cubrid-mcp-server
```

또는 `pipx`로:

```bash
pipx run cubrid-mcp-server
```

소스에서 실행:

```bash
git clone https://github.com/cubrid-lab/cubrid-mcp-server.git
cd cubrid-mcp-server
python -m venv .venv && source .venv/bin/activate
pip install -e .
cubrid-mcp-server
```

Windows에서는 `source .venv/bin/activate` 대신 `.venv\Scripts\activate`(명령 프롬프트) 또는 `.\.venv\Scripts\Activate.ps1`(PowerShell)로 가상 환경을 활성화하세요.

## MCP 클라이언트 연동

### Claude Desktop

Claude Desktop 설정 파일에 추가합니다(Settings → Developer → Edit Config로 열 수 있습니다).

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "cubrid": {
      "command": "uvx",
      "args": ["cubrid-mcp-server"],
      "env": {
        "CUBRID_HOST": "localhost",
        "CUBRID_USER": "readonly_user",
        "CUBRID_PASSWORD": "secret",
        "CUBRID_DATABASE": "mydb"
      }
    }
  }
}
```

### Claude Code

프로젝트 디렉터리에서 서버를 추가합니다. 작은따옴표를 그대로 두세요. 그래야 Claude Code가
비밀번호 대신 `${CUBRID_PASSWORD}` 참조를 저장하고, 서버를 시작할 때 환경 변수를 읽습니다.

```bash
claude mcp add \
  --env CUBRID_HOST=localhost \
  --env CUBRID_USER=readonly_user \
  --env 'CUBRID_PASSWORD=${CUBRID_PASSWORD}' \
  --env CUBRID_DATABASE=mydb \
  --transport stdio cubrid -- uvx cubrid-mcp-server
```

Windows에서는 PowerShell에서 줄 끝의 백슬래시를 빼고 한 줄로 실행합니다. 기본값인 로컬 범위는
서버 설정을 프로젝트 밖의 `~/.claude.json`에 저장합니다. 팀과 공유하려면 프로젝트 루트의
`.mcp.json`을 사용합니다. 이 파일은 버전 관리에 넣기 위한 파일이므로, 비밀번호를 직접 쓰지 말고
환경 변수를 참조하세요.

```json
{
  "mcpServers": {
    "cubrid": {
      "command": "uvx",
      "args": ["cubrid-mcp-server"],
      "env": {
        "CUBRID_HOST": "localhost",
        "CUBRID_USER": "readonly_user",
        "CUBRID_PASSWORD": "${CUBRID_PASSWORD}",
        "CUBRID_DATABASE": "mydb"
      }
    }
  }
}
```

두 경우 모두 각자 Claude Code를 시작하는 환경에 `CUBRID_PASSWORD`를 설정합니다. 값이 없으면
서버가 `${CUBRID_PASSWORD}`라는 글자를 그대로 받아 로그인에 실패합니다. Bash나 Zsh에서는 다음
명령으로 비밀번호를 입력받습니다. 화면에 표시되지 않고 셸 기록에도 남지 않습니다. 그다음 같은
터미널에서 `claude`를 시작하세요.

```bash
IFS= read -rs CUBRID_PASSWORD && export CUBRID_PASSWORD
```

PowerShell에서는 다음 명령을 사용합니다.

```powershell
$env:CUBRID_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'CUBRID password' -AsSecureString)).Password
```

### Cursor

홈 디렉터리의 `~/.cursor/mcp.json`에 추가합니다. 프로젝트의 `.cursor/mcp.json`은 커밋되기 쉬우므로
비밀번호를 넣지 마세요.

```json
{
  "mcpServers": {
    "cubrid": {
      "command": "uvx",
      "args": ["cubrid-mcp-server"],
      "env": {
        "CUBRID_HOST": "localhost",
        "CUBRID_USER": "readonly_user",
        "CUBRID_PASSWORD": "secret",
        "CUBRID_DATABASE": "mydb"
      }
    }
  }
}
```

## 보안

서버는 기본적으로 **읽기 전용**입니다. 코드 수준의 SQL 화이트리스트는 `SELECT`, `SHOW`, `DESC`, `DESCRIBE`, `WITH` 문만 허용하며, 다중 문장 쿼리는 거부됩니다. CUBRID에는 `EXPLAIN` 문이 없으므로 실행 계획은 `explain_query` 도구를 사용하세요(`SET TRACE ON` 아래에서 문장을 실행한 뒤 롤백합니다).

읽기 전용 모드는 `INCR`, `DECR`, 시리얼 증가(`NEXT_VALUE`, `NEXTVAL`, `SERIAL_NEXT_VALUE`), 클릭 카운터 `WITH INCREMENT FOR`도 거부합니다. 이들은 `SELECT` 안에서 데이터를 바꾸고, 롤백으로 되돌려지지 않으며, **`SELECT` 권한만으로 막을 수 없습니다**. [보안 모델](ko/SECURITY_MODEL.md)을 참고하세요.

> **SQL 키워드 검사는 가드레일이자 심층 방어이며 보안 경계가 아닙니다.** 주된 통제는 전용 최소 권한 데이터베이스 계정입니다: 모델에 필요한 테이블에만 **SELECT 권한을 가진 CUBRID 사용자**로 서버를 실행하고, `dba`나 소유자 계정을 재사용하지 말며, 계정에는 필요한 최소 권한만 부여하고 DDL 권한은 부여하지 마세요. 자세한 내용은 [`SECURITY.md`](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/SECURITY.md)를 참고하세요.

### 쓰기 모드 (옵트인)

쓰기 접근은 **기본적으로 비활성화**됩니다. `CUBRID_MCP_WRITE=1`을 설정하면 단일 `INSERT`/`UPDATE`/`DELETE` 문을 명시적 트랜잭션(성공 시 커밋, 오류 시 롤백)으로 실행하는 `execute_write` 도구가 등록됩니다. 쓰기 모드가 꺼져 있으면 도구 자체가 등록되지 않아 MCP 기능 탐색에 쓰기 경로가 노출되지 않습니다.

제약 사항:

- **단일 DML 문만 허용.** 독립 실행형 읽기, DDL(`CREATE`/`ALTER`/`DROP`/`TRUNCATE`), 트랜잭션 제어, 다중 문장 입력은 거부됩니다. (단일 DML 안의 서브쿼리는 합법적으로 허용됩니다.)
- **DDL은 의도적으로 미지원.** `execute_write`는 DML 도구(`INSERT`/`UPDATE`/`DELETE`)이고 `execute_query`는 읽기 전용이므로 `CREATE`/`ALTER`/`DROP`/`TRUNCATE`는 양쪽 모두에서 거부됩니다. (서버는 autocommit을 끈 pycubrid를 사용하며, 테스트한 CUBRID 버전(10.2, 11.2, 11.4)에서 DDL은 트랜잭션에 속해 커밋하지 않으면 롤백됩니다. 따라서 이 제외는 DDL 자동 커밋이 아니라 도구 계약에 근거합니다.)
- **쓰기 모드는 연결 단위.** 읽기 도구와 동일한 `connection` 인자를 받으며, 대상 연결의 설정으로 강제됩니다.
- `execute_query`는 쓰기 모드 플래그나 `CUBRID_MCP_READONLY` 때문에 쓰기 경로가 되지 않습니다. `CUBRID_MCP_READONLY=0`이어도 쓰기·DDL·트랜잭션 제어 문장, 메서드 호출(`CALL`, `EVALUATE`)과 `KILL`은 실행 전에 거부되어 `CALL login(...)`으로 세션 사용자를 바꿀 수 없고, `SELECT` 안에서 데이터를 바꾸는 `INCR`, `DECR`, 시리얼 증가, 클릭 카운터도 거부되며, 결과 집합을 반환하지 않는 문장은 롤백됩니다. `CUBRID_MCP_READONLY=0`으로 `execute_query`를 통해 쓰기를 보내던 클라이언트는 `execute_write`로 전환해야 합니다.

## 로깅

서버는 MCP **stdio 전송**을 사용하며 `stdout`은 JSON-RPC 프로토콜 스트림으로 예약됩니다. **모든 로그는 `stderr`로 출력**되며, 로그 레벨 기본값은 `INFO`입니다. LLM 클라이언트에 반환되는 오류는 **민감정보 제거(redaction) 처리**됩니다 — 예외 카테고리(예: `query failed: OperationalError`)만 반환되고 전체 세부 정보는 운영자를 위해 stderr에 기록됩니다. 스키마 세부 사항, 호스트명, SQL 조각, 설정 값이 클라이언트에 노출되지 않습니다.

### 감사 로깅 (옵트인)

`CUBRID_MCP_AUDIT_LOG=1`을 설정하면 실행된 모든 문장(`execute_query`, `explain_query`, `execute_write`)에 대해 **stderr**에 구조화된 JSON 한 줄이 기록됩니다. 기본은 꺼짐이며 연결별로 적용됩니다.

| 필드 | 설명 |
|-------|------|
| `tool` | 문장을 실행한 MCP 도구 |
| `connection` | 문장을 실행한 연결 이름. 이름 없는 기본 연결은 `default` |
| `status` | `ok` 또는 `error` |
| `category` | 선행 SQL 키워드만 (예: `SELECT`, `WITH`), 주석과 문자열 리터럴을 제거한 뒤 읽음 — 전체 문장은 절대 기록 안 함 |
| `identifiers` | `FROM`/`JOIN` 뒤, `INSERT`/`REPLACE`/`MERGE`의 `INTO` 뒤, 문장 맨 앞이나 `WITH` 절 다음에 오는 `UPDATE` 뒤에서 식별자 정규식으로 추출한 테이블 이름. 식별자가 아닌 것(값, 리터럴, 표현식)은 버려짐. `INTO`와 `UPDATE` 뒤에서는 따옴표 없는 이름만 기록됨(큰따옴표로 감싼 이름은 서버가 `ansi_quotes=no`로 실행되면 문자열 리터럴이기 때문) |
| `sql_length` | 제출된 SQL의 글자 수 |
| `row_count`, `truncated` | 결과 크기 및 잘림 여부 (성공 시만) |
| `duration_ms` | 호출 소요 시간 (정수 밀리초) |
| `error_type` | 실패 시 예외 클래스 이름만 |

**원본 SQL 텍스트, 바인드 파라미터, 리터럴 값은 절대 기록되지 않습니다.**

`CUBRID_MCP_MAX_SQL_LENGTH`를 초과해 거부된 문장은 분석하지 않습니다. 이때 `error` 레코드 한 건에는 `category: null`, `identifiers: []`, 숫자 `sql_length`만 담기므로 지나치게 긴 요청이 감사 로그를 위한 어휘 분석 비용을 만들지 않습니다.

## 개발

```bash
git clone https://github.com/cubrid-lab/cubrid-mcp-server.git
cd cubrid-mcp-server
python -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip   # dev 그룹은 pip >= 25.1이 필요합니다
make install        # python -m pip install -e . --group dev
make doctor         # 필요한 도구 확인

# 린트, 포맷 검사 및 타입 검사 (ruff check ., ruff format --check ., mypy)
make check

# 95% 커버리지 하한을 적용한 단위 테스트 (데이터베이스 불필요)
make test

# make가 시작하고 항상 제거하는 실행 전용 Compose CUBRID에서 통합 테스트
make integration    # 기본값 CUBRID_VERSION=11.4 CUBRID_TEST_PORT=33000

# 이미 실행 중인 CUBRID 서버를 대상으로 하는 통합 테스트.
# 통합 테스트 전용: 본인이 관리하는 폐기 가능한 로컬 테스트 데이터베이스에서만 dba를 사용합니다.
# MCP 클라이언트 설정과 실제 도구 사용에는 빠른 시작의 mcp_reader 계정을 사용합니다.
export CUBRID_HOST=localhost CUBRID_USER=dba CUBRID_PASSWORD="" CUBRID_DATABASE=demodb
make integration-local

# 수동 작업용 영속 로컬 CUBRID (docker-compose.yml); make integration은 이 프로젝트를 건드리지 않습니다
make docker-up      # 127.0.0.1:33000의 demodb (CUBRID_VERSION, CUBRID_TEST_PORT)
make docker-down    # 데이터 볼륨은 유지합니다. make docker-clean은 볼륨을 삭제합니다
```

CI도 같은 Make 타깃을 호출합니다. `make help`로 전체 목록을 볼 수 있고, 각 타깃은
[CONTRIBUTING.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/CONTRIBUTING.md)에 설명되어 있습니다.

실제 서버를 사용하는 공유 세션 동시 호출 회귀 테스트만 실행할 수도 있습니다:

```bash
pytest tests/test_integration.py::TestCubridIntegration::test_concurrent_tool_calls_serialize_shared_session -q
```

같은 캐시된 Database 연결에서 `explain_query`와 `execute_query`를 프로세스
내에서 동시에 호출합니다. 쿼리는 실제 트레이스 컨텍스트가 기존 RLock을 해제할
때까지 기다려야 합니다. 독립적인 응답, 세션 재사용 및 커서 정리를 확인하며,
MCP stdio 전송의 동시성, 커넥션 풀 또는 요청별 트랜잭션 격리를 검증하는 것은
아닙니다.

## 도움 받기

1. 빠른 시작이 중간에 멈췄다면 [문제가 생기면](ko/quickstart.md#if-something-fails)에서 메시지를 찾아보세요.
2. 직접 구성한 환경이라면 오류 메시지와 해결 방법을 모아 둔 [문제 해결](ko/TROUBLESHOOTING.md)부터 확인하세요.
3. 그래도 해결되지 않으면 [SUPPORT.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/SUPPORT.md)에서 질문하거나 버그를 신고할 곳을 확인하세요(이슈는 영어로 작성합니다).

비밀번호, 연결 문자열, 공개해도 되지 않는 쿼리 결과는 절대 붙여 넣지 마세요. 취약점은 [SECURITY.md](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/SECURITY.md#reporting-a-vulnerability)에 적힌 방법으로 비공개로 신고하세요.

## 관련 프로젝트

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — 이 서버가 기반으로 하는 순수 Python DB-API 2.0 드라이버
- [sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid) — CUBRID용 SQLAlchemy 2.0–2.1 방언
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — 이 스택을 사용하는 원커맨드 앱 템플릿을 포함한 68개의 실행 가능한 예제

## 고지

> 이 프로젝트는 CUBRID 개발자 도구를 위한 독립 오픈소스 이니셔티브인 [CUBRID Lab](https://github.com/cubrid-lab)의 일부이며, CUBRID Corporation 또는 공식 CUBRID 프로젝트와 제휴, 후원, 보증 관계가 없습니다.

## 라이선스

MIT ([`LICENSE`](https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/LICENSE) 참고).
