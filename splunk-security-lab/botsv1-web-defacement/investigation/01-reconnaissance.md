# 01. 정찰 (Reconnaissance)

**상황**
- 웹사이트 `imreallynotbatman.com` 변조 신고 접수
- 침투 전 취약점 탐색(정찰) 흔적부터 확인

**가정**
- 웹 취약점 스캐너는 사람과 다르게 행동
  - 짧은 시간에 많은 요청
  - 매우 다양한 경로 요청
  - 4xx 에러 증가
  - User-Agent에 스캐너 흔적 (위조 가능, 보조 근거)

## 1. 넓게 보기: 사이트 요청 IP 분포

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com"
| stats count by src_ip
| sort - count
```

| src_ip | 요청 수 | 비율 |
| --- | --- | --- |
| 40.80.148.42 | 17,437 | 약 93% |
| 23.22.63.114 | 1,235 | 약 7% |

- 요청 IP는 2개뿐
- 1위가 2위의 약 14배
- 건수만으로는 판정 불가 → 행동 비교

## 2. 좁게 보기: IP별 행동 비교

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com"
| eval is_err=if(status>=400 AND status<500, 1, 0)
| stats count dc(uri_path) as path values(http_user_agent) as agent
        sum(is_err) as errors min(_time) as first_seen max(_time) as last_seen by src_ip
| eval error_rate=round(errors/count*100, 1)
| eval first_seen=strftime(first_seen, "%Y-%m-%d %H:%M:%S"),
       last_seen=strftime(last_seen, "%Y-%m-%d %H:%M:%S")
```

| 항목 | 40.80.148.42 | 23.22.63.114 |
| --- | --- | --- |
| 요청 수 | 17,437 | 1,235 |
| 서로 다른 경로 | 1,871 | 1 |
| 4xx 비율 | 11.6% | 0% |
| User-Agent | 공격 문자열 다수 | `Python-urllib/2.7` |
| 활동 시간 (KST) | 06:36:45 ~ 07:22:27 | 06:45:09 ~ 06:46:53 |

![IP별 행동 비교](../assets/01-reconnaissance-ip-profile.png)

- 23.22.63.114 활동 시간은 `site="imreallynotbatman.com"` 조건 기준
- IP 직접 접속 요청까지 포함하면 07:21:34까지 활동 (→ [02-initial-access](02-initial-access.md) 5번)

**40.80.148.42 User-Agent의 공격 시도**
- SQL 인젝션: `waitfor delay '0:0:9'`, `pg_sleep(3)`
- XSS: `<script>alert(12345)</script>`
- 명령어 삽입: `$(nslookup ...)`
- 스캐너 표시: `acunetix_wvs_security_test`
- 검색 봇 위장: `Googlebot/2.1`

**가정과 다른 점**
- 4xx 비율 11.6%로 예상보다 낮음
- 있는 페이지에 공격값을 넣는 요청이 많아 정상 응답 다수
- 지표 하나가 아닌 여러 지표로 판정 필요

## 3. 교차 검증: suricata 경보

```
index=botsv1 earliest=0 sourcetype=suricata src_ip=40.80.148.42 event_type=alert
| stats count by alert.signature
| sort - count
```

- 40.80.148.42 출발 경보 538건
- 경보 종류 51개

| 웹 로그에서 본 공격 | suricata 경보 (건수) |
| --- | --- |
| Acunetix 문자열 | Acunetix Scan Detected (45) |
| XSS | Script tag in URI (103), Onmouseover (48) |
| SQL 인젝션 | SELECT FROM (33), Sleep Time Delay (32) |
| 명령어 삽입 | cmd.exe In URI (10), CVE-2014-6271 (36) |

**차단 여부**

```
index=botsv1 earliest=0 sourcetype=suricata src_ip=40.80.148.42 event_type=alert
| stats count by alert.action
```

- 538건 전부 `allowed`
- 경보만 발생, 차단·대응 없음
- 추정: IDS 모드라면 차단 불가 구조 → 대응 공백 문제

![경보 조치](../assets/01-reconnaissance-suricata-action.png)

## 4. 빈칸 확인: src_ip 없는 1,031건

```
index=botsv1 earliest=0 sourcetype=stream:http site="imreallynotbatman.com" NOT src_ip=*
| stats count by c_ip
```

- 1,031건 전부 `c_ip` = 40.80.148.42
- 제3의 공격자 없음
- 스캐너 실제 요청: 18,468건
- `src_ip`만 쓰면 스캐너 요청 약 5.6% 누락
- 탐지 룰에서 `coalesce(src_ip, c_ip)` 사용 예정

## 판정

**40.80.148.42: Acunetix 웹 취약점 스캐너로 정찰**
- 웹 로그: 경로 1,871개, User-Agent 공격 문자열
- IDS: 경보 538건, 스캐너 이름 직접 탐지

**23.22.63.114: 정찰 단계에서는 판정 보류**
- 관리자 페이지 1개에 1분 44초간 1,235건 (초당 약 12건)
- 스캐너 활동 중간에 등장
- ② 초기 침투에서 브루트 포스로 확인 (→ [02-initial-access](02-initial-access.md))

## 타임라인 (KST)

| 시각 | 내용 |
| --- | --- |
| 06:36:45 | 40.80.148.42 스캔 시작 |
| 06:45:09 | 23.22.63.114 관리자 페이지 집중 요청 시작 |
| 06:46:53 | 23.22.63.114 관리자 페이지 마지막 요청 |
| 07:22:27 | 40.80.148.42 마지막 요청 |
