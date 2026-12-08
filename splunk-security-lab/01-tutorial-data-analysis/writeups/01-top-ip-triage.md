# 조사 기록 01: 구매·에러 상위 IP 트리아지

- **데이터**: `index=book sourcetype=access_combined_wcookie` (Buttercup Games 웹 서버 로그)
- **질문**: 구매와 4xx 에러가 모두 가장 많은 IP는 위협인가?
- **결론**: 정상 사용자. 민감 경로 요청은 다수 IP에 공통된 무차별 요청이며, 성공한 요청 없음

## 조사 흐름

**1. 상태코드 분포 확인**
```spl
index=book sourcetype=access_combined_wcookie
| stats count by status
| sort count
```
- 200(성공) 약 86.7%, 4xx 약 7.8%, 5xx 약 5.5%
- 403(접근 금지)이 228건으로 가장 적음

**2. 구매 상위 IP**
```spl
index=book sourcetype=access_combined_wcookie action=purchase status=200
| stats count by clientip
| sort - count
```
- 1위: `87.194.216.51`

**3. 4xx 에러 상위 IP**
```spl
index=book sourcetype=access_combined_wcookie status>=400 status<500
| stats count by clientip
| sort - count
| head 5
```
- 1위: `87.194.216.51` (84건), 구매 1위와 같은 IP

**4. 해당 IP의 에러 상세**
```spl
index=book sourcetype=access_combined_wcookie status>=400 status<500 clientip="87.194.216.51"
| stats count by uri_path, status
| sort - count
```
- 대부분 정상 페이지(`/cart.do`, `/product.screen` 등)의 408·406·400 에러
- 🚩 `/passwords.pdf`, `/hidden/...` 등 민감 경로 404 요청이 섞여 있음

**5. 민감 경로가 이 IP만의 행위인지 비교**
```spl
index=book sourcetype=access_combined_wcookie uri_path="/passwords.pdf"
| stats dc(clientip) as ip_count
```
- 54개 IP가 같은 경로를 요청 → 표적 정찰이 아닌 배경 소음

**6. 요청 성공 여부 확인**
```spl
index=book sourcetype=access_combined_wcookie uri_path="/passwords.pdf" status=200
```
- 0건 → 파일 노출 없음

## 판정

| 대상 | 판정 | 조치 |
| --- | --- | --- |
| `87.194.216.51` | 활동량이 많은 정상 사용자 | 불필요 |
| `/passwords.pdf` 요청 | 다수 IP의 무차별 요청, 모두 실패 | 불필요 |

## 배운 점

- 건수만 보면 활동량이 많은 정상 사용자를 공격자로 오판할 수 있음 → 비율로 판단 필요
- 수상한 행위는 **다른 IP와 비교**해서 표적성인지 먼저 확인
- "누가 시도했나"보다 **"시도가 성공했나"**가 더 중요
