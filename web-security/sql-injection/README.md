# SQL Injection : 공격 재현과 두 가지 패치

> 3학년 2학기 취약점 분석 실습을 다시 정리한 프로젝트입니다.
> Flask + MSSQL로 만든 구매내역 조회 페이지에서 SQL Injection으로 **다른 테이블의 개인정보까지 빼내는 과정**을 재현하고,
> Prepared Statement와 Stored Procedure 두 방식으로 막았습니다. bWAPP에서 UNION 기반 공격도 단계별로 진행했습니다.

| 항목 | 내용 |
| --- | --- |
| 기간 | 2022년 2학기 (2026년 공개용으로 재정리) |
| 환경 | Python 3, Flask, pyodbc, MSSQL / bee-box v1.6(bWAPP, MySQL) |
| 핵심 | 문자열로 이어 붙인 쿼리 → 따옴표·주석·UNION 공격 → 파라미터 바인딩으로 패치 |

## 폴더 구조

```
sql-injection/
├─ app/
│  ├─ db.py                         # DB 연결 (접속 정보는 .env에서 읽음)
│  ├─ vulnerable.py                 # 취약한 조회 페이지
│  ├─ patch_prepared_statement.py   # 패치 1: Prepared Statement
│  ├─ patch_stored_procedure.py     # 패치 2: Stored Procedure
│  ├─ insert_prepared_statement.py  # INSERT에도 파라미터 바인딩 적용 실험
│  └─ templates/sql_injection.html  # 검색 화면 (실행된 SQL도 함께 표시)
├─ db/
│  ├─ 01_schema.sql                 # 테이블
│  ├─ 02_seed.sql                   # 실습용 가짜 데이터
│  └─ 03_stored_procedure.sql       # 패치 2용 프로시저
└─ docs/
   ├─ bwapp-union.md                # bWAPP UNION 공격 단계
   └─ images/                       # 실습 당시 캡처
```

## 실행 방법

1. MSSQL에서 `db/` 아래 SQL 파일을 번호 순서대로 실행합니다.
2. `.env.example`을 `.env`로 복사하고 DB 접속 정보를 채웁니다.
3. 패키지를 설치하고 앱 하나를 골라 실행합니다. 모두 `127.0.0.1:5000`에서 뜨므로 한 번에 하나씩 실행합니다.

```bash
pip install -r requirements.txt
cd app
python vulnerable.py        # 또는 patch_prepared_statement.py, patch_stored_procedure.py, insert_prepared_statement.py
```

4. 브라우저에서 `http://127.0.0.1:5000/item_search`에 접속해 회원 아이디(`tom`)를 검색합니다.

![정상 검색: tom의 구매내역과 실행된 SQL](docs/images/01-normal-search.png)

> 로컬 실습 전용입니다. 취약한 앱은 외부에 노출된 서버에서 실행하지 마세요.

## 1. 왜 취약한가

`vulnerable.py`는 사용자가 입력한 아이디를 SQL 문자열 중간에 그대로 이어 붙입니다.

```python
search_sql = "select o.member_id, s.food_name, o.buy_count, o.buy_date, " \
             "s.price, (s.price * o.buy_count) " \
             "total_price from order_record o(nolock) " + \
             "join supermarket s(nolock) " + \
             "on s.food_no = o.food_no " + \
             "where o.member_id = '" + search_text + "' " + \
             "order by o.buy_count desc"
```

입력값이 **데이터**가 아니라 **SQL 문장의 일부**로 해석되기 때문에, 따옴표 하나로 문장 구조를 바꿀 수 있습니다.

## 2. 공격 재현

### 2-1. 따옴표로 문법 깨기

입력: `'`

```sql
... where o.member_id = ''' order by o.buy_count desc
```

따옴표가 3개가 되어 문법 오류가 납니다. 입력값이 쿼리에 그대로 붙는다는 증거입니다.
디버그 모드라 DB 오류 메시지와 쿼리 일부가 화면에 그대로 노출된 점도 공격자에게는 힌트가 됩니다.

![따옴표 입력 시 DB 문법 오류](docs/images/02-quote-error.png)

### 2-2. 주석으로 뒷부분 무력화

입력: `tom' --`

```sql
... where o.member_id = 'tom' --' order by o.buy_count desc
```

`--` 뒤가 주석 처리되어 오류 없이 결과가 나옵니다. 자세히 보면 `order by o.buy_count desc`까지 주석이 되어 **정렬 순서가 정상 검색과 달라졌습니다**. 공격자가 쿼리 끝을 마음대로 정할 수 있게 된 상태입니다.

![주석으로 뒷부분을 지운 결과: 정렬이 사라짐](docs/images/03-comment-bypass.png)

### 2-3. UNION으로 다른 테이블의 개인정보 조회

원래 쿼리의 컬럼 수(6개)에 맞춰 `secret_member` 테이블을 덧붙입니다.

입력:

```
tom' union all select member_id + member_number + email, '', 0, '2021-01-01', 1, 1 from secret_member(nolock) --
```

구매내역 화면에 **조회 기능과 전혀 상관없는 회원번호·이메일**이 함께 출력됩니다. 실제 서비스였다면 개인정보 유출 사고입니다.

같은 흐름(컬럼 수 맞추기 → DB 정보 → `information_schema`로 테이블 목록)을 bWAPP에서도 진행했습니다: [docs/bwapp-union.md](docs/bwapp-union.md)

## 3. 패치

두 방식 모두 핵심은 같습니다. **SQL 문장 구조는 미리 고정하고, 입력값은 파라미터로만 전달**합니다.

| | 패치 1: Prepared Statement | 패치 2: Stored Procedure |
| --- | --- | --- |
| 코드 | `cursor.execute("... where o.member_id = ? ...", search_text)` | `cursor.execute("{CALL Select_Buy_Items (?)}", search_text)` |
| 쿼리 위치 | 애플리케이션 코드 | DB 안의 프로시저 |
| 장점 | 코드만 고치면 바로 적용 | 앱 계정에 프로시저 실행 권한만 줄 수 있음(최소 권한) |
| 주의 | 모든 쿼리에 빠짐없이 적용해야 함 | 프로시저 안에서 동적 SQL을 만들면 다시 취약 |

패치 후 2-3의 입력을 넣으면, 입력 전체가 하나의 아이디 문자열로 취급되어 결과가 0건이 됩니다.

조회뿐 아니라 저장도 마찬가지입니다. `insert_prepared_statement.py`는 `tom' --` 같은 입력을 `escape_test` 테이블에 INSERT 해서, 따옴표가 문장을 깨지 않고 글자 그대로 저장되는지 확인하는 실험입니다. (원본 실습 코드에는 `commit`이 빠져 있어 실제로는 저장되지 않았던 것을 정리하면서 고쳤습니다.)

### 실습 코드에 남겨 둔 것과 실무라면 더 할 것

- 화면에 실행된 SQL을 그대로 보여 주는 부분과 `debug=True`는 **학습용**입니다. 실서비스에서는 쿼리와 오류 상세를 사용자에게 노출하지 않아야 공격자가 2-1 같은 확인을 못 합니다.
- 원본 실습 코드에는 DB 비밀번호가 코드에 적혀 있었습니다. 공개하면서 `.env`로 분리했습니다(`app/db.py`).
- 입력값 검증(아이디 형식 화이트리스트)과 DB 계정 최소 권한은 파라미터 바인딩과 함께 쓰는 보조 방어입니다.

## 4. 로그에 남는 흔적 (탐지 관점)

공격을 막는 것과 별개로, 시도가 있었는지 **찾아낼 수 있어야** 대응할 수 있습니다.

| 공격 단계 | 남는 문자열 예 | 어디서 보이나 |
| --- | --- | --- |
| 문법 깨기 | `'`, `%27` | 요청 파라미터, DB 오류 로그 |
| 주석 | `--`, `#`, `%23` | 요청 파라미터 |
| UNION | `union all select`, `union%20select` | 요청 파라미터 |
| 메타데이터 조회 | `information_schema`, `user()`, `version()` | 요청 파라미터 |

여기서 놓치기 쉬운 점이 있습니다. bWAPP처럼 **GET** 요청이면 페이로드가 URL에 실려 웹 서버 access log에 그대로 남지만,
이 저장소의 Flask 앱은 검색어를 **POST** 본문으로 받기 때문에 일반 access log에는 `/item_search` 경로만 남고 페이로드는 보이지 않습니다.
POST 공격까지 보려면 WAF 로그, 애플리케이션 로그, DB 오류·감사 로그를 함께 봐야 합니다.

이 흔적을 Splunk로 수집해 탐지 룰을 만드는 작업은 다음 프로젝트로 이어집니다.

## 배운 점

- SQL Injection의 원인은 특정 문자가 아니라 **데이터와 코드가 섞이는 구조**입니다. 그래서 특수문자 필터링보다 파라미터 바인딩이 근본 대책입니다.
- 공격은 한 번에 성공하지 않고 `확인 → 구조 파악 → 정보 탈취` 단계를 밟습니다. 앞 단계에서 끊을수록 피해가 작습니다.
- 방어 코드가 있어도 탐지는 따로 설계해야 합니다. 요청 방식(GET/POST)에 따라 보이는 로그가 달라집니다.
