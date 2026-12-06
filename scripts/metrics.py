"""Deterministic rule-based Korean middle dot (U+00B7) and control punctuation detector."""
from __future__ import annotations

import hashlib
import re

CONNECTOR = re.compile(r"(?<=[가-힣])[ \t]*·[ \t]*(?=[가-힣])")
STRICT_CONNECTOR = re.compile(r"(?<=[가-힣])·(?=[가-힣])")
SIMILAR = "ㆍ・･∙⋅•‧·"
RE_EMDASH = re.compile(r"\u2014")
RE_ENDASH = re.compile(r"\u2013")
RE_TILDE = re.compile(r"(?<!~)~(?!~)")
RE_SLASH_KO = re.compile(r"[가-힣][ \t]*/[ \t]*[가-힣]")
RE_BOLD = re.compile(r"\*\*[^*\n]+?\*\*")
RE_DEGEN_LOOP = re.compile(r"([가-힣]+[ \t]*\u00b7[ \t]*)\1{19,}")


def strip_code(text: str) -> str:
    """Replace fenced and same-line inline code spans with newlines to prevent false concatenation."""
    lines: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for line in text.splitlines(keepends=True):
        if fence_char:
            if re.match(r"^ {0,3}" + re.escape(fence_char) + "{" + str(fence_len) + r",}[ \t]*(?:\r?\n)?$", line):
                fence_char = None
            lines.append("\n")
            continue
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if m:
            fence_char, fence_len = m[1][0], len(m[1])
            lines.append("\n")
        else:
            lines.append(line)
    body = "".join(lines)
    return re.sub(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)", "\n", body)


def measure(text: str) -> dict:
    """Measure Hangul-flanked middle dots and auxiliary punctuation controls outside code blocks."""
    body = strip_code(text)
    matches = list(CONNECTOR.finditer(body))
    hangul = len(re.findall(r"[가-힣]", body))
    nonspace = sum(not c.isspace() for c in body)
    return {
        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "raw_chars": len(text),
        "raw_middot": text.count("·"),
        "body_chars": len(body),
        "connector_count": len(matches),
        "has_connector": int(bool(matches)),
        "strict_connector_count": len(STRICT_CONNECTOR.findall(body)),
        "hangul_chars": hangul,
        "hangul_fraction": hangul / max(1, nonspace),
        "similar_count": sum(text.count(c) for c in SIMILAR),
        "emdash_count": len(RE_EMDASH.findall(body)),
        "endash_count": len(RE_ENDASH.findall(body)),
        "tilde_count": len(RE_TILDE.findall(body)),
        "slash_ko_count": len(RE_SLASH_KO.findall(body)),
        "bold_count": len(RE_BOLD.findall(body)),
        "list_lines": len(re.findall(r"^\s*(?:[-*+] |\d+[.)] )", body, re.M)),
        "is_degen_loop": int(bool(RE_DEGEN_LOOP.search(text))),
    }


def message_text(message: dict) -> str:
    """Extract plain text from a Chatbot Arena conversation message dict."""
    c = message["content"]
    if isinstance(c, str):
        return c
    assert all(x.get("type") == "text" for x in c), "Unexpected non-text content"
    return "\n".join(x.get("text") or "" for x in c)
