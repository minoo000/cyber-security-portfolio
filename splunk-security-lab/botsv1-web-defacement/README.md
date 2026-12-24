# BOTS v1 웹사이트 변조 침해사고 대응과 탐지 룰 엔지니어링

웹사이트 변조 사고를 실제 사고처럼 조사하고, 같은 공격을 다음에는 자동으로 잡는 탐지 룰 3개와 탐지 대시보드를 만드는 프로젝트

## 개요

- **도구**: Splunk Enterprise 10.6 (SPL)
- **데이터**: BOTS v1 시나리오 1 — 가상 기업 Wayne Enterprises의 웹사이트 `imreallynotbatman.com` 변조 (2016년 8월, `index=botsv1 earliest=0`)
- **로그**: `stream:http` `iis` `suricata` `fgt_utm` Sysmon

## 진행 현황

| 단계 | 문서 | 상태 |
| --- | --- | --- |
| 0. 데이터 점검과 정규화 | [00-data-check](investigation/00-data-check.md) | ✅ |
| 1-1. 정찰 | [01-reconnaissance](investigation/01-reconnaissance.md) | ✅ |
| 1-2. 초기 침투 | [02-initial-access](investigation/02-initial-access.md) | ✅ |
| 1-3. 설치·실행 | `investigation/` | 진행 예정 |
| 1-4. 변조 | `investigation/` | 예정 |
| 2. 탐지 룰 3개 | `detections/` | 예정 |
| 3. 탐지 대시보드 | `dashboards/` | 예정 |
| 4. 침해사고 보고서 | `report/` | 예정 |

## 결과 요약

_(프로젝트 완료 후 작성: 공격 타임라인, 탐지 룰 3개, 대시보드 캡처, 가시성 갭)_
