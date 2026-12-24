# 02. 초기 침투 (Initial Access)

**상황**
- 정찰 중 23.22.63.114가 경로 하나에 짧은 시간 집중 요청
- 취약점을 찾은 뒤 침투를 시도한 것으로 추정

**가정**
- 관리자 로그인 페이지에 비밀번호를 반복 대입
- 대입 중 맞은 비밀번호로 실제 로그인

## 1. 넓게 보기: 요청 경로와 방식

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com" src_ip=23.22.63.114
| stats count by uri_path http_method
```

| uri_path | http_method | 건수 |
| --- | --- | --- |
| `/joomla/administrator/index.php` | GET | 823 |
| `/joomla/administrator/index.php` | POST | 412 |

- 대상: Joomla 관리자 로그인 페이지
- POST 412건 = 로그인 정보를 412번 전송

## 2. 좁게 보기: 보낸 비밀번호

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com" src_ip=23.22.63.114 http_method=POST
| rex field=form_data "passwd=(?<pw>[^&]+)"
| stats count dc(pw)
```

- 시도 412번, 서로 다른 비밀번호 412개
- ID는 `admin` 고정, 비밀번호만 변경
- 같은 비밀번호 반복 없음 → 목록을 순서대로 넣는 사전 대입 공격
- MITRE ATT&CK: T1110.001 (Password Guessing)

## 3. 성공 여부: 두 IP가 함께 쓴 비밀번호

**가정**
- 비밀번호를 맞혔다면 그 비밀번호로 다시 로그인하러 옴
- 다른 IP에서 같은 비밀번호가 나오면 맞힌 비밀번호일 가능성

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com"
    uri_path="/joomla/administrator/index.php" http_method=POST
| rex field=form_data "passwd=(?<pw>[^&]+)"
| eval ip=coalesce(src_ip, c_ip)
| stats count values(ip) dc(ip) as ip_count by pw
| where ip_count>=2
```

- 두 IP가 모두 쓴 비밀번호는 `batman` 하나뿐

![두 IP가 쓴 비밀번호](../assets/02-batman-two-ips.png)

**시간 순서**

```
... (위와 같은 조건과 rex, eval)
| where pw="batman"
| stats count min(_time) as first_seen max(_time) as last_seen by ip
```

| 시각 (KST) | IP | 내용 |
| --- | --- | --- |
| 06:46:33 | 23.22.63.114 | 브루트 포스 중 `batman` 대입 |
| 06:48:05 | 40.80.148.42 | `batman` 하나만 입력 |

![batman 시간 순서](../assets/02-batman-timeline.png)

- 40.80.148.42는 다른 비밀번호를 대입하지 않음
- 처음부터 정답을 알고 온 행동
- 판단: 23.22.63.114가 찾은 비밀번호를 40.80.148.42가 사용

## 4. 교차 검증: iis

```
index=botsv1 earliest=0 sourcetype=iis src_ip=23.22.63.114
| stats count by cs_method
```

```
index=botsv1 earliest=0 sourcetype=iis src_ip=23.22.63.114
| stats count by sc_status
```

- iis POST 412건 = stream:http POST 412건
- 네트워크 기록과 웹 서버 기록 일치 → 브루트 포스 확정
- 필드 별칭으로 iis의 `c_ip`를 `src_ip`로 검색

**상태 코드**
- 303 응답 412건 = POST 건수
- 로그인 시도마다 같은 응답이 온 것으로 추정
- 상태 코드만으로 로그인 성공 구분 불가

## 5. 추가 발견: `/joomla/agent.php`

iis에서 관리자 페이지 외 다른 경로 발견

```
index=botsv1 earliest=0 sourcetype=iis src_ip=23.22.63.114 cs_uri_stem="/joomla/agent.php"
| stats count min(_time) as first_seen max(_time) as last_seen by sc_status cs_method
```

| 응답 | 방식 | 건수 | 시각 (KST) |
| --- | --- | --- | --- |
| 200 | GET | 193 | 06:55:22 ~ 07:21:34 |
| 500 | GET | 1 | 07:06:19 |

![agent.php 요청](../assets/02-agent-php-iis.png)

**stream:http에서 안 보였던 이유**
- 해당 요청의 `site` 값은 `71.39.18.126` (IP 직접 접속)
- `site="imreallynotbatman.com"` 조건에 걸러짐
- 검색 조건을 좁히면 증거를 놓칠 수 있음

**해석**
- 확실: Joomla 기본 파일이 아닌 경로에 정상 응답 → 서버에 파일 존재
- 확실: 비밀번호를 알아낸 뒤 약 8초 간격으로 26분간 반복 접속
- 추정: 서버에 심은 파일과 주기적으로 통신 (원격 제어 목적)
- 파일을 올린 주체와 시점은 ③ 설치·실행에서 확인

## 판정

**23.22.63.114: 관리자 계정 사전 대입 공격**
- `admin` 계정에 비밀번호 412개 대입
- 비밀번호 `batman` 확보

**40.80.148.42: 확보한 비밀번호로 관리자 로그인 시도**
- 대입 없이 `batman` 하나만 입력
- 실제 권한 획득 여부는 ③에서 로그인 후 행동으로 확인

## 타임라인 (KST)

| 시각 | 내용 |
| --- | --- |
| 06:45:09 | 23.22.63.114 브루트 포스 시작 |
| 06:46:33 | `batman` 대입 |
| 06:46:53 | 브루트 포스 종료 |
| 06:48:05 | 40.80.148.42 `batman`으로 로그인 시도 |
| 06:55:22 | 23.22.63.114 agent.php 반복 접속 시작 |
| 07:21:34 | agent.php 마지막 접속 |
