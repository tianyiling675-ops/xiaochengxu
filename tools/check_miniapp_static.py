from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MINIAPP = ROOT / "apps" / "wechat-miniapp"

MOJIBAKE_PATTERNS = ["锛", "涓", "鎺", "璇", "鐨", "�"]
OLD_COLOR_PATTERNS = ["#24312f", "#2f6254", "#f6f7f4", "#dde3dd", "#eef3ef"]
WXML_RISK_PATTERNS = [
    re.compile(r"\{\{[^}]*\|\|"),
    re.compile(r"\{\{[^}]*\?"),
    re.compile(r"\{\{[^}]*\.nakshatra\.name"),
    re.compile(r"\{\{[^}]*\.nakshatra\.pada"),
]
WXSS_RISK_PATTERNS = [
    re.compile(r"display\s*:\s*grid"),
    re.compile(r"display\s*:\s*inline-flex"),
    re.compile(r"\bgap\s*:"),
    re.compile(r"overflow-wrap\s*:\s*anywhere"),
    re.compile(r"calc\("),
]
WXML_TAG_PATTERN = re.compile(r"<\s*(/?)\s*([A-Za-z][\w-]*)([^>]*)>")
WXML_VOID_TAGS = {"input", "image"}


def fail(message: str) -> None:
    raise SystemExit(message)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def check_json() -> None:
    for path in MINIAPP.rglob("*.json"):
        try:
            json.loads(read_text(path))
        except Exception as exc:
            fail(f"invalid json: {path}: {exc}")


def strip_ts_for_balance(text: str) -> str:
    result: list[str] = []
    i = 0
    state = "code"
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""

        if state == "code":
            if ch == "/" and nxt == "/":
                state = "line_comment"
                result.append(" ")
                i += 2
                continue
            if ch == "/" and nxt == "*":
                state = "block_comment"
                result.append(" ")
                i += 2
                continue
            if ch in ("'", '"', "`"):
                state = ch
                result.append(" ")
                i += 1
                continue
            result.append(ch)
            i += 1
            continue

        if state == "line_comment":
            if ch == "\n":
                state = "code"
                result.append("\n")
            else:
                result.append(" ")
            i += 1
            continue

        if state == "block_comment":
            if ch == "*" and nxt == "/":
                state = "code"
                result.append("  ")
                i += 2
            else:
                result.append("\n" if ch == "\n" else " ")
                i += 1
            continue

        if state in ("'", '"', "`"):
            if ch == "\\":
                result.append("  ")
                i += 2
                continue
            if ch == state:
                state = "code"
            result.append("\n" if ch == "\n" else " ")
            i += 1
            continue

    if state not in ("code", "line_comment"):
        fail(f"unterminated TypeScript string/comment")
    return "".join(result)


def check_ts_balance() -> None:
    pairs = {"(": ")", "{": "}", "[": "]"}
    closing = {value: key for key, value in pairs.items()}
    for path in MINIAPP.rglob("*.ts"):
        if "location_catalog.ts" in str(path):
            continue
        text = strip_ts_for_balance(read_text(path))
        stack: list[tuple[str, int, int]] = []
        line = 1
        col = 0
        for ch in text:
            if ch == "\n":
                line += 1
                col = 0
                continue
            col += 1
            if ch in pairs:
                stack.append((ch, line, col))
            elif ch in closing:
                if not stack or stack[-1][0] != closing[ch]:
                    fail(f"unbalanced TypeScript bracket: {path}:{line}:{col}")
                stack.pop()
        if stack:
            opener, opener_line, opener_col = stack[-1]
            fail(f"unclosed TypeScript bracket {opener}: {path}:{opener_line}:{opener_col}")


def check_text_risks() -> None:
    for path in MINIAPP.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix not in {".ts", ".wxml", ".wxss", ".json"}:
            continue
        if path.name.startswith("location_catalog"):
            continue
        text = read_text(path)
        if not text.strip() and (path.suffix in {".ts", ".wxml", ".json"} or path.name == "app.wxss"):
            fail(f"empty miniapp source file: {path}")
        for pattern in MOJIBAKE_PATTERNS + OLD_COLOR_PATTERNS:
            if pattern in text:
                fail(f"risky text pattern {pattern!r}: {path}")
        if path.suffix == ".wxml":
            for pattern in WXML_RISK_PATTERNS:
                if pattern.search(text):
                    fail(f"risky WXML expression {pattern.pattern}: {path}")
        if path.suffix == ".wxss":
            for pattern in WXSS_RISK_PATTERNS:
                if pattern.search(text):
                    fail(f"risky WXSS pattern {pattern.pattern}: {path}")


def check_wxml_balance() -> None:
    for path in MINIAPP.rglob("*.wxml"):
        text = re.sub(r"<!--.*?-->", "", read_text(path), flags=re.S)
        stack: list[tuple[str, int]] = []
        for match in WXML_TAG_PATTERN.finditer(text):
            closing, tag, attrs = match.groups()
            line = text.count("\n", 0, match.start()) + 1
            if attrs.strip().endswith("/") or tag in WXML_VOID_TAGS:
                continue
            if closing:
                if not stack:
                    fail(f"unexpected closing WXML tag </{tag}>: {path}:{line}")
                opener, opener_line = stack.pop()
                if opener != tag:
                    fail(f"mismatched WXML tag <{opener}> from line {opener_line} closed by </{tag}>: {path}:{line}")
                continue
            stack.append((tag, line))
        if stack:
            opener, opener_line = stack[-1]
            fail(f"unclosed WXML tag <{opener}>: {path}:{opener_line}")


def check_api_config() -> None:
    path = MINIAPP / "config" / "api.ts"
    text = read_text(path)
    if 'isDevtoolsRuntime() || ACTIVE_API_ENV === "devtools"' not in text:
        fail(f"devtools API guard missing: {path}")
    if "API_BASE_URLS.devtools, API_BASE_URLS.device" in text:
        fail(f"devtools API fallback must not include device URL: {path}")


def check_package_size_risks() -> None:
    duplicate_catalog = MINIAPP / "data" / "location_catalog.json"
    if duplicate_catalog.exists():
        fail(f"duplicate miniapp catalog should not be packaged: {duplicate_catalog}")


def main() -> None:
    if not MINIAPP.exists():
        fail(f"miniapp not found: {MINIAPP}")
    check_json()
    check_ts_balance()
    check_text_risks()
    check_wxml_balance()
    check_api_config()
    check_package_size_risks()
    print("miniapp static check passed")


if __name__ == "__main__":
    main()
