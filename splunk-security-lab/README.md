# Splunk Security Lab

Splunk SPL로 로그를 분석하고, 실무에서 쓸 수 있는 위협 탐지 룰을 설계하는 실습

- **환경**: Splunk Enterprise 10.6 (Windows, 로컬 단일 인스턴스)

## 구성

| 단계 | 폴더 | 데이터 | 내용 |
| --- | --- | --- | --- |
| 기초 | [01-tutorial-data-analysis](01-tutorial-data-analysis/) | 게임 웹쇼핑몰 **Buttercup Games**의 7일 치 웹·인증·판매 로그 (`index=book`) | SPL 검색·통계, 이상 징후 조사, 운영 대시보드 |
| 심화 | [02-botsv1-threat-hunting](02-botsv1-threat-hunting/) | 가상 기업 **Wayne Enterprises**의 2016년 침해사고 로그 (`index=botsv1`) | 웹사이트 변조·랜섬웨어 사고 역추적, 탐지 룰 설계 |

각 폴더 구조

```
queries/      탐지·분석 SPL (.spl)
dashboards/   대시보드 정의(XML)와 캡처
writeups/     조사 기록
```

## 진행 현황

- [x] Splunk 설치, 데이터셋 적재
- [ ] SPL 기초: 검색, 파이프라인, `stats` `eval` `rex` `lookup` *(진행 중)*
- [ ] 쿼리 최적화
- [ ] 대시보드 구성
- [ ] BOTS v1 시나리오 1: 웹사이트 변조
- [ ] BOTS v1 시나리오 2: Cerber 랜섬웨어
- [ ] 탐지 룰 설계
