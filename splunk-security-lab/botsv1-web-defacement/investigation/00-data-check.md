# 00. 데이터 점검과 정규화

**목적**
- 조사 전 로그 필드 추출 상태 확인
- 빈칸이 실제 누락인지 표본 문제인지 구분
- 로그마다 다른 IP 필드 이름 통일

## 1. 사용 로그

| sourcetype | 용도 | 판정 |
| --- | --- | --- |
| `stream:http` | 웹 요청 | ⚠️ 일부 누락 |
| `iis` | 웹 서버 기록 | ✅ |
| `suricata` | 네트워크 경보 | ✅ |
| `fgt_utm` | 방화벽 | ✅ |
| `XmlWinEventLog` | Sysmon 프로세스 실행 | ✅ 수정 후 |

**핵심 필드**
- `stream:http`: `src_ip` `uri_path` `status` `form_data`
- `iis`: `c_ip` `cs_uri_stem` `sc_status`
- `suricata`: `alert.signature` `alert.severity`
- `fgt_utm`: `srcip` `dstip` `action`
- Sysmon: `Image` `CommandLine` `ParentImage` `MD5`

**남은 확인 사항**
- `stream:http` 표본 1,000건 중 `src_ip` 849건만 값 존재
- 원인은 ① 정찰 단계에서 확인 예정

## 2. Sysmon 필드 미추출 해결

**증상**
- `host` `source` 등 기본 필드만 존재
- `Image` `CommandLine` 필드 없음

**원인 1: Add-on 미설치**
- BOTS v1 요구 앱 목록에 Sysmon Add-on 포함
- Splunk Add-on for Sysmon 5.0.2 설치

**원인 2: source 이름 불일치**
- 설치 후에도 필드 없음
- Add-on은 아래 source에만 필드 추출 적용
  - `XmlWinEventLog:Microsoft-Windows-Sysmon/Operational`
- BOTS 데이터의 실제 source
  - `WinEventLog:Microsoft-Windows-Sysmon/Operational`
- 앞부분 `Xml` 유무 차이

![source 불일치](../assets/00-sysmon-source-mismatch.png)

**해결**
- Add-on의 `local/props.conf`에 BOTS source용 설정 추가
- 추출 규칙은 기본 설정 그대로 사용

```
[source::WinEventLog:Microsoft-Windows-Sysmon/Operational]
REPORT-sysmon = sysmon-eventid, ..., sysmon-data, ...
```

**결과**
- `EventCode=1`(프로세스 생성) 767건 전부 필드 값 존재
- Add-on이 sourcetype을 `XmlWinEventLog`로 변경
- 이후 검색은 `sourcetype=XmlWinEventLog` 사용

## 3. 빈칸 점검

**배경**
- `head 1000` 표본에서 suricata 경보 필드 안 보임
- 같은 표본에서 Sysmon `CommandLine` 안 보임
- 표본 문제인지 전체 기간 집계로 확인

**suricata `event_type`**
- 8종 합계 5,078,376건 = 전체 건수
- 빈 값 0건
- alert 1,360건 존재, 경보 필드 전부 값 존재

![suricata event_type](../assets/00-suricata-event-type.png)

**Sysmon `EventCode`**
- 6종 합계 830,389건 = 전체 건수
- 3(네트워크 연결) 659,112건으로 대부분 차지
- 1(프로세스 생성) 767건 존재

![Sysmon EventCode](../assets/00-sysmon-eventcode.png)

**교훈**
- 표본에 없어도 데이터에는 있을 수 있음
- 판정은 검색 완료(✓) 후 진행
- 진행 중 화면은 중간 결과

## 4. 필드 매핑

**방식**
- IP 필드를 `src_ip` `dest_ip`로 통일
- 이미 같은 이름을 쓰는 로그는 그대로 사용
- 별칭은 `iis` `fgt_utm` 2개만 생성

| 로그 | `src_ip` | `dest_ip` |
| --- | --- | --- |
| `stream:http` | 그대로 | 그대로 |
| `iis` | `c_ip` 별칭 | `s_ip` 별칭 |
| `suricata` | 그대로 | 그대로 |
| `fgt_utm` | `srcip` 별칭 | `dstip` 별칭 |
| Sysmon | Add-on 제공 | Add-on 제공 |

**검증**
- 원래 필드 건수와 별칭 필드 건수 비교
- `iis`: 22,614 = 22,614
- `fgt_utm`: 257,477 = 257,477

**결과**
- 공격자 IP 하나로 5개 로그 동시 검색 가능
