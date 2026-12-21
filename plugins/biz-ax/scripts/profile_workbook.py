#!/usr/bin/env python3
"""
profile_workbook.py — xlsx 워크북을 '구조만' 프로파일링한다. (수치 적재 아님)

산출:
  - 시트 목록(숨김 여부), 각 시트 대략 행·열 수, 헤더(첫 행) 필드명
  - RAW 후보 시트 표시(RAW/Raw_*/*RAW/EDW/BestDW/NERP 패턴)
  - PII 헤더 탐지(대표자/연락처/주소/사업자(등록)번호/메일 등) → 적재 제외 권고
  - 템플릿 오염 신호(#REF! 다수, 숨김 시트 제목이 다른 조직 템플릿)

사용:
  python3 profile_workbook.py <xlsx경로> [--rows N] [--json]

원칙(가드레일):
  - 값(매출 수치)은 출력하지 않는다. 헤더 필드명·행수·시트명까지만.
  - 대용량은 read_only=True, data_only=True 로 연다.
  - 의존: openpyxl (pip install openpyxl)
"""
import argparse
import json
import re
import sys

RAW_PATTERNS = [
    re.compile(r"^RAW$", re.I),
    re.compile(r"^Raw[_\-]", re.I),
    re.compile(r"RAW$", re.I),
    re.compile(r"EDW", re.I),
    re.compile(r"BestDW", re.I),
    re.compile(r"NERP", re.I),
]

PII_HEADERS = [
    "대표자", "대표자명", "성명", "담당자명",
    "연락처", "휴대폰", "전화", "핸드폰",
    "주소",
    "사업자등록번호", "사업자번호", "사업자 등록번호",
    "이메일", "메일주소", "e-mail", "email",
]


def is_raw_sheet(name: str) -> bool:
    return any(p.search(name) for p in RAW_PATTERNS)


def find_pii(headers) -> list:
    hits = []
    for h in headers:
        if h is None:
            continue
        hs = str(h).strip().lower()
        for key in PII_HEADERS:
            if key.lower() in hs:
                hits.append(str(h).strip())
                break
    return hits


def profile(path: str, header_rows: int = 1):
    try:
        from openpyxl import load_workbook
    except ImportError:
        print("[ERR] openpyxl 필요: pip install openpyxl", file=sys.stderr)
        raise SystemExit(3)

    wb = load_workbook(path, read_only=True, data_only=True)
    result = {"file": path, "sheet_count": len(wb.sheetnames), "sheets": []}

    for ws in wb.worksheets:
        hidden = getattr(ws, "sheet_state", "visible") != "visible"
        # read_only 모드에서 max_row/max_col은 신뢰 낮을 수 있어 라벨링만
        max_row = ws.max_row
        max_col = ws.max_column

        headers = []
        ref_count = 0
        row_iter = ws.iter_rows(min_row=1, max_row=max(1, header_rows), values_only=True)
        for row in row_iter:
            for cell in row:
                if cell is None:
                    continue
                sval = str(cell)
                if "#REF!" in sval:
                    ref_count += 1
                headers.append(sval.strip())

        pii = find_pii(headers)
        sheet_info = {
            "name": ws.title,
            "hidden": hidden,
            "approx_rows": max_row,
            "approx_cols": max_col,
            "raw_candidate": is_raw_sheet(ws.title),
            "headers": [h for h in headers if h][:60],
            "pii": pii,
            "ref_errors_in_header": ref_count,
        }
        result["sheets"].append(sheet_info)

    wb.close()
    return result


def print_human(result: dict):
    print(f"# {result['file']} — 시트 {result['sheet_count']}개")
    any_pii = False
    for s in result["sheets"]:
        tags = []
        if s["hidden"]:
            tags.append("숨김")
        if s["raw_candidate"]:
            tags.append("RAW후보")
        if s["pii"]:
            tags.append("PII")
            any_pii = True
        if s["ref_errors_in_header"]:
            tags.append(f"#REF!x{s['ref_errors_in_header']}")
        tagstr = f" [{', '.join(tags)}]" if tags else ""
        print(f"\n## {s['name']}{tagstr}  (~{s['approx_rows']}행 × {s['approx_cols']}열)")
        if s["pii"]:
            print(f"   ⚠️ PII 필드: {', '.join(s['pii'])}  → 적재 제외(필드명까지만)")
        if s["headers"]:
            print(f"   헤더: {' | '.join(s['headers'])}")
    if any_pii:
        print("\n⚠️ PII 포함 시트 발견 — 해당 시트는 노션/리포트에 수치·레코드 적재 금지.")


def main() -> int:
    ap = argparse.ArgumentParser(description="xlsx 구조 프로파일링(수치 미적재)")
    ap.add_argument("xlsx_path")
    ap.add_argument("--rows", type=int, default=1, help="헤더로 읽을 상단 행 수(기본 1)")
    ap.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = ap.parse_args()

    result = profile(args.xlsx_path, header_rows=args.rows)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
