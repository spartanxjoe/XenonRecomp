#!/usr/bin/env python3
"""
Verify recomp_report.json / AUTO logs produced by XenonRecomp (shipped tool output).

Does not reimplement the recompiler. Validates real artifacts from XenonRecomp.exe:
  - report JSON keys and types written by Recompiler::WriteReport
  - optional AUTO: lines from AutoDetectSaveRestoreHelpers
  - optional jump-table TOML switch count from XenonAnalyse

Usage:
  python tools/verify_recomp_metrics.py --report path/to/recomp_report.json
  python tools/verify_recomp_metrics.py --report ... --auto-log ... --jumptable ...
  python tools/verify_recomp_metrics.py --expect-auto 8 --expect-switch-na
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_REPORT_KEYS = {
    "function_count": int,
    "switch_table_count": int,
    "unrecognized_instructions": int,
    "decode_failures": int,
    "switch_outside_function": int,
    "premature_function_ends": int,
}

AUTO_HELPERS = (
    "__restgprlr_14",
    "__savegprlr_14",
    "__restfpr_14",
    "__savefpr_14",
    "__restvmx_14",
    "__savevmx_14",
    "__restvmx_64",
    "__savevmx_64",
)

AUTO_RE = re.compile(
    r"^AUTO:\s+(__restgprlr_14|__savegprlr_14|__restfpr_14|__savefpr_14|"
    r"__restvmx_14|__savevmx_14|__restvmx_64|__savevmx_64)\s*=\s*0x([0-9A-Fa-f]+)",
    re.M,
)


def verify_report(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, typ in REQUIRED_REPORT_KEYS.items():
        if key not in data:
            raise SystemExit(f"FAIL report missing key: {key}")
        if not isinstance(data[key], typ):
            raise SystemExit(f"FAIL report {key} type {type(data[key])} want {typ}")
        if data[key] < 0:
            raise SystemExit(f"FAIL report {key} negative: {data[key]}")
    if data["function_count"] <= 0:
        raise SystemExit("FAIL function_count must be > 0 for a real recomp")
    print(
        f"OK report: functions={data['function_count']} "
        f"switches={data['switch_table_count']} "
        f"switch_outside={data['switch_outside_function']} "
        f"unrecognized={data['unrecognized_instructions']}"
    )
    return data


def _read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return path.read_text(encoding="utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return path.read_text(encoding="utf-8-sig")
    # PowerShell *>> sometimes writes UTF-16 without relying on BOM alone
    if b"\x00" in raw[:64]:
        return path.read_text(encoding="utf-16")
    return path.read_text(encoding="utf-8", errors="replace")


def verify_auto_log(path: Path, expect: int) -> dict[str, str]:
    text = _read_text(path)
    found = {m.group(1): m.group(2) for m in AUTO_RE.finditer(text)}
    missing = [h for h in AUTO_HELPERS if h not in found]
    if missing:
        raise SystemExit(f"FAIL AUTO missing helpers: {missing}")
    if len(found) != expect:
        raise SystemExit(f"FAIL AUTO count {len(found)} != expect {expect}")
    for name, va in found.items():
        if int(va, 16) == 0:
            raise SystemExit(f"FAIL AUTO {name} is zero")
    print(f"OK AUTO: {len(found)}/{expect} helpers non-zero")
    return found


def count_switches(path: Path) -> int:
    text = path.read_text(encoding="utf-8", errors="replace")
    return len(re.findall(r"^\[\[switch\]\]", text, re.M))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", type=Path, help="recomp_report.json from XenonRecomp")
    ap.add_argument("--auto-log", type=Path, help="log containing AUTO: lines")
    ap.add_argument("--expect-auto", type=int, default=8)
    ap.add_argument("--jumptable", type=Path, help="XenonAnalyse TOML")
    ap.add_argument(
        "--expect-switch-na",
        action="store_true",
        help="Require jumptable to have zero [[switch]] entries (RB2-style N/A)",
    )
    ap.add_argument(
        "--min-unrecognized",
        type=int,
        default=None,
        help="Optional lower bound on unrecognized_instructions (prove cliff exists)",
    )
    args = ap.parse_args()

    if not args.report and not args.auto_log and not args.jumptable:
        ap.error("need at least one of --report / --auto-log / --jumptable")

    data = None
    if args.report:
        data = verify_report(args.report)
        if args.min_unrecognized is not None:
            if data["unrecognized_instructions"] < args.min_unrecognized:
                raise SystemExit(
                    f"FAIL unrecognized {data['unrecognized_instructions']} "
                    f"< min {args.min_unrecognized}"
                )
            print(f"OK unrecognized >= {args.min_unrecognized}")

    if args.auto_log:
        verify_auto_log(args.auto_log, args.expect_auto)

    if args.jumptable:
        n = count_switches(args.jumptable)
        print(f"OK jumptable switches={n}")
        if args.expect_switch_na and n != 0:
            raise SystemExit(f"FAIL expected switch N/A (0 tables) got {n}")
        if args.expect_switch_na:
            print("OK switch KPI marked N/A (0 [[switch]] entries)")
        if data is not None and data["switch_table_count"] != n:
            # report uses config switch map size; empty TOML => 0
            if n == 0 and data["switch_table_count"] == 0:
                pass
            elif n != data["switch_table_count"]:
                print(
                    f"WARN report switch_table_count={data['switch_table_count']} "
                    f"vs TOML {n}"
                )

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
