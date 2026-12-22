# 팀 구조 · F/up 라벨 · 노션 좌표 (sales-ax 공통 reference)

> D2C영업담당 팀/파트와 F/up(담당) 라벨, 정합 대상 노션 좌표. **URL·DB ID는 설정값(좌표)이라 문서에 둬도 되며**,
> 실제 과제명·매출·고객/거래선 정보는 넣지 않는다(public repo). 예시는 `{팀}`·`{과제}`·`{값}` 플레이스홀더.

---

## 1. 팀 옵션 (정본 = 신재호 회의록 DB와 1:1 동일)

질의·적재의 크로스 필터를 위해 **`팀` select 옵션은 신재호 회의록 DB와 문자열까지 동일**하게 쓴다(advisor 권고).

| 팀 옵션 (정본) | 색 | 스펙의 별칭(동의) |
|---|---|---|
| `D2C운영팀` | blue | D2C운영파트 |
| `D2C영업1팀` | green | — |
| `D2C영업2팀` | orange | — |
| `온라인임직원몰팀` | purple | — |
| `임직원구독직영업팀` | pink | 온라인구독직영업팀 |
| `홈스타일파트` | brown | — |
| `담당 공통` | gray | (담당 전체/공통 안건) |

> 스펙의 F/up 5팀(D2C영업1팀·D2C영업2팀·온라인임직원몰팀·온라인구독직영업팀·D2C운영파트)은 위 정본의 부분집합 + 별칭.
> **별칭이 입력되면 정본 옵션으로 정규화**해 적재한다(예: "D2C운영파트"→`D2C운영팀`, "온라인구독직영업팀"→`임직원구독직영업팀`).
> 홈스타일파트는 신재호 초안엔 팀홈이 있으나 스펙 F/up 5팀엔 없음 — 옵션으론 유지(회의록 DB 정합).

### F/up(담당) 라벨
- 이미지#1 회의록의 **F/up 컬럼 = 지시/Comment를 처리할 담당팀**. 소속팀(`팀`)과 다를 수 있으므로 트래커에서 **`F/up팀`을 별도 속성**으로 둔다(위 같은 옵션 목록).

---

## 2. 노션 좌표 (정합 대상 · 미생성 구분)

### 이미 존재 (정합 대상 — 중복 생성 금지)
- **D2C영업담당 회의록 (초안)** (신재호 책임): https://app.notion.com/p/43d2340652348187b6a0e8ff706b51aa
  - 운영 원칙: 회의록은 **회의록 DB 한 곳**에만, **회의 1건 = 1행**, 팀 홈은 팀 필터 뷰만, 템플릿에 **AI 회의노트(녹취) 블록** 기본 탑재.
- **회의록 DB** (meeting-level): https://app.notion.com/p/43d23406523481589013c69b5359cbed
  - `data_source`: `collection://43d23406-5234-812c-870e-000baa36dcbe` — 스키마는 [`db-schema.md`](./db-schema.md) DB-A.
- **D2C영업담당 홈**: https://app.notion.com/p/8facf63669204eaf8ad477676128176d
- 팀 홈(6):
  - D2C운영팀 홈 — https://app.notion.com/p/43d23406523481b28574df27cfafea96
  - D2C영업1팀 홈 — https://app.notion.com/p/43d2340652348199b2b3ef3eb308278f
  - D2C영업2팀 홈 — https://app.notion.com/p/43d23406523481898590fb727362dd0b
  - 온라인임직원몰팀 홈 — https://app.notion.com/p/43d23406523481a3896fe10ef2e4a464
  - 임직원구독직영업팀 홈 — https://app.notion.com/p/43e234065234812c91e8c8924c136a37
  - 홈스타일파트 홈 — https://app.notion.com/p/43e23406523481078684ed7eaf993965

### 아직 미생성 (좌표 placeholder — 후속 단계에서 생성·바인딩)
- **영업 과제 트래커 DB** (신규, 우리가 설계): `data_source: collection://<SALES-TRACKER-TBD>` — [`db-schema.md`](./db-schema.md) DB-B.
  - DB가 미바인딩이면 스킬은 **"영업 과제 트래커 DB 미바인딩(config placeholder) — 생성 후 좌표 설정 필요"**로 안내하고 적재/질의를 중단한다(biz-ax가 DB ID를 설정값으로 둔 것과 동일).

> 좌표 바인딩 방법: `db-schema.md`의 placeholder를 실제 `collection://…`로 치환(생성은 후속).
