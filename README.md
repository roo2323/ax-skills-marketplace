# ax-skills — 온라인그룹 매출 AX 스킬 마켓플레이스

김도훈(D2C플랫폼팀)이 유지하는 매출 AX 스킬 배포용 Claude 플러그인 마켓플레이스.
그룹장 등 사용자는 이 레포를 마켓플레이스로 추가해 `biz-ax` 플러그인 하나로 4종 스킬을 받는다.

## 설치
**Claude Code CLI (자동 업데이트):**
```
claude plugin marketplace add <이 레포 git URL>
claude plugin install biz-ax@ax-skills
```
마켓플레이스 auto-update 켜면 새 버전 자동 반영.

**Claude 앱 (claude.ai / 데스크톱):**
Plugins → Add → Add marketplace → 이 레포 URL 입력 → `biz-ax` 설치.
※ 앱은 추가 시점 1회 임포트 — 업데이트는 수동 재확인.
전제: 앱에 **Notion + Microsoft 365** 커넥터 연결 + 매출지표 허브 읽기공유.

## 포함 스킬 (plugins/biz-ax/skills)
- **biz-mail-survey** — 매출 메일 양식 전수조사(디스커버리)
- **biz-status-query** — 사업현황 자연어 질의 + 신호등
- **biz-mail-collect** — Outlook 메일 → 노션 허브 수집·적재
- **biz-daily-report** — 최신월 종합 데일리 리포트(판매·매출·신호등·리스크·전망·구독·OBS·VOC, 양식근거 블록·읽기 전용·예약 브리핑)
- **biz-sales-review** - 그룹장용 영업팀 회의록·주간보고 읽기 전용·단방향 조회(영업담당 회의록 DB를 읽기만, 쓰지 않음)

## 버전
- 0.7.0 - biz-sales-review 신규 스킬(그룹장이 영업팀 회의록·주간보고를 읽기 전용·단방향으로 조회). 영업담당 회의록 DB(sales-ax 정본) 읽기 계약 사본 + 데모 시드 더미. 분리 원칙(영업담당은 biz-ax 매출 상세 불가, 역방향만) 스킬 가드레일로 명시.
- 0.6.0 — biz-daily-report 종합 브리핑 확장(판매·매출현황/리스크·이슈/OBS/VOC 블록 추가, 블록별 양식(F번호) 근거).
- 0.5.0 — biz-daily-report 추가(최신월 읽기 전용 브리핑: 신호등·리스크·연간전망·구독).
- 0.4.0 — 집계·질의 인덱스 DB 선독(status-query 1순위)·collect dual-build.
- 0.1.0 — 초기(월페이지 기반). 다음: 원문 보존 + 인덱스 DB 구조 반영 예정.
