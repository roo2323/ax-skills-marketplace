#!/usr/bin/env python3
"""
unzip_cp949.py — CP949(euc-kr) 파일명 zip을 안전하게 해제한다. (F7 온라인그룹 원단위)

배경:
  한국 Windows에서 만든 zip은 내부 파일명이 CP949로 저장되는데, zip 스펙상
  인코딩 플래그가 없어 파이썬 zipfile이 파일명을 cp437로 잘못 디코딩한다.
  → `name.encode('cp437').decode('cp949')` 로 원래 한글명을 복원한다.

사용:
  python3 unzip_cp949.py <zip경로> [-d 출력디렉터리] [--list]

원칙:
  - 원본 zip은 수정하지 않는다(읽기 전용).
  - 출력은 $HOME 하위 스크래치 권장(원본 폴더에 쓰지 않는다).
  - --list: 해제 없이 복원된 파일명만 출력(승인 전 미리보기용).
"""
import argparse
import os
import sys
import zipfile


def restore_name(name: str) -> str:
    """cp437로 잘못 디코딩된 이름을 cp949로 복원. 실패 시 원본 유지."""
    try:
        return name.encode("cp437").decode("cp949")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return name


def safe_join(base: str, *paths: str) -> str:
    """zip-slip 방지: 결과 경로가 base 밖으로 벗어나면 거부."""
    target = os.path.realpath(os.path.join(base, *paths))
    base_real = os.path.realpath(base)
    if not (target == base_real or target.startswith(base_real + os.sep)):
        raise ValueError(f"unsafe path escapes output dir: {paths}")
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description="CP949 파일명 zip 안전 해제")
    ap.add_argument("zip_path", help="해제할 zip 경로")
    ap.add_argument("-d", "--dest", default=None,
                    help="출력 디렉터리 (기본: $HOME/ax_unzip/<zip이름>)")
    ap.add_argument("--list", action="store_true",
                    help="해제하지 않고 복원된 파일명만 출력")
    args = ap.parse_args()

    if not os.path.isfile(args.zip_path):
        print(f"[ERR] zip 파일 없음: {args.zip_path}", file=sys.stderr)
        return 2

    stem = os.path.splitext(os.path.basename(args.zip_path))[0]
    stem = restore_name(stem)
    dest = args.dest or os.path.join(
        os.path.expanduser("~"), "ax_unzip", stem)

    with zipfile.ZipFile(args.zip_path) as zf:
        infos = zf.infolist()
        if args.list:
            print(f"# {args.zip_path} — {len(infos)}개 항목 (복원명)")
            for info in infos:
                kind = "DIR " if info.is_dir() else "FILE"
                print(f"{kind}\t{info.file_size:>12,}\t{restore_name(info.filename)}")
            return 0

        os.makedirs(dest, exist_ok=True)
        extracted = 0
        for info in infos:
            restored = restore_name(info.filename)
            out_path = safe_join(dest, restored)
            if info.is_dir():
                os.makedirs(out_path, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with zf.open(info) as src, open(out_path, "wb") as dst:
                dst.write(src.read())
            extracted += 1
        print(f"[OK] {extracted}개 파일 해제 → {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
