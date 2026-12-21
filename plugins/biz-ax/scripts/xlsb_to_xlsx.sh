#!/usr/bin/env bash
# xlsb_to_xlsx.sh — LibreOffice headless로 .xlsb → .xlsx 변환. (F4·F5 PC/모니터, F7 ①-⑤/⑥)
#
# 배경:
#   MS365 커넥터는 xlsb(바이너리 엑셀)를 반환하지 못한다. PC에 받은 파일을
#   LibreOffice(soffice)로 xlsx 변환한 뒤 openpyxl 등으로 파싱한다.
#   - 약 4MB: 수십 초.
#   - 14MB 이상: 3분 초과 타임아웃 빈발 → 타임아웃을 늘리고 실패 시 재시도.
#
# 사용:
#   xlsb_to_xlsx.sh <입력.xlsb> [출력디렉터리]
#   SOFFICE_BIN, TIMEOUT_SMALL, TIMEOUT_LARGE 환경변수로 재정의 가능.
#
# 원칙:
#   - 원본은 수정/이동하지 않는다. 출력은 지정 디렉터리(기본 $HOME/ax_convert).
#   - 파일명에 ■, (~, 공백 등이 있으면 먼저 안전한 이름으로 복사 후 변환한다.
set -euo pipefail

SOFFICE_BIN="${SOFFICE_BIN:-soffice}"
TIMEOUT_SMALL="${TIMEOUT_SMALL:-120}"   # <14MB (초)
TIMEOUT_LARGE="${TIMEOUT_LARGE:-480}"   # >=14MB (초)
RETRIES="${RETRIES:-2}"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <input.xlsb> [out_dir]" >&2
  exit 2
fi

SRC="$1"
OUT_DIR="${2:-$HOME/ax_convert}"

if [[ ! -f "$SRC" ]]; then
  echo "[ERR] 입력 파일 없음: $SRC" >&2
  exit 2
fi

# soffice 탐색 (macOS 기본 설치 경로 폴백)
if ! command -v "$SOFFICE_BIN" >/dev/null 2>&1; then
  if [[ -x "/Applications/LibreOffice.app/Contents/MacOS/soffice" ]]; then
    SOFFICE_BIN="/Applications/LibreOffice.app/Contents/MacOS/soffice"
  else
    echo "[ERR] soffice(LibreOffice) 없음. 설치 후 SOFFICE_BIN 지정." >&2
    exit 3
  fi
fi

mkdir -p "$OUT_DIR"

# 안전한 이름으로 스크래치에 복사 (■, (~, 공백 → _ )
SAFE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/ax_xlsb.XXXXXX")"
trap 'rm -rf "$SAFE_DIR"' EXIT
base="$(basename "$SRC")"
safe_base="$(printf '%s' "$base" | tr ' ■()~/' '______')"
[[ "$safe_base" == *.xlsb ]] || safe_base="${safe_base}.xlsb"
cp "$SRC" "$SAFE_DIR/$safe_base"

# 크기별 타임아웃 선택
size_bytes="$(wc -c < "$SRC" | tr -d ' ')"
if (( size_bytes >= 14*1024*1024 )); then
  TO="$TIMEOUT_LARGE"
  echo "[INFO] $(( size_bytes/1024/1024 ))MB (대용량) → 타임아웃 ${TO}s"
else
  TO="$TIMEOUT_SMALL"
  echo "[INFO] $(( size_bytes/1024/1024 ))MB → 타임아웃 ${TO}s"
fi

# timeout 커맨드 (macOS는 gtimeout일 수 있음)
TIMEOUT_CMD=""
if command -v timeout >/dev/null 2>&1; then TIMEOUT_CMD="timeout"; fi
if command -v gtimeout >/dev/null 2>&1; then TIMEOUT_CMD="gtimeout"; fi

convert_once() {
  local profile; profile="$(mktemp -d "${TMPDIR:-/tmp}/ax_lo_profile.XXXXXX")"
  local rc=0
  if [[ -n "$TIMEOUT_CMD" ]]; then
    "$TIMEOUT_CMD" "$TO" "$SOFFICE_BIN" --headless \
      -env:UserInstallation="file://$profile" \
      --convert-to xlsx --outdir "$OUT_DIR" "$SAFE_DIR/$safe_base" || rc=$?
  else
    "$SOFFICE_BIN" --headless \
      -env:UserInstallation="file://$profile" \
      --convert-to xlsx --outdir "$OUT_DIR" "$SAFE_DIR/$safe_base" || rc=$?
  fi
  rm -rf "$profile"
  return $rc
}

attempt=0
while (( attempt <= RETRIES )); do
  attempt=$((attempt+1))
  echo "[INFO] 변환 시도 $attempt/$((RETRIES+1)) …"
  if convert_once; then
    out="$OUT_DIR/${safe_base%.xlsb}.xlsx"
    if [[ -f "$out" ]]; then
      echo "[OK] 변환 완료 → $out"
      exit 0
    fi
  fi
  echo "[WARN] 변환 실패(타임아웃 가능). 재시도 대기…" >&2
  sleep 3
done

echo "[ERR] 변환 실패: $SRC (타임아웃/크기). 대용량은 분할·백그라운드 전략 필요." >&2
exit 4
