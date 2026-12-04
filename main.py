#!/usr/bin/env python3
"""Single-number BTC price call for 21:00 WIB, 5 Dec 2026.

The program emits one fixed forecast line: it stores the line in
``entry.txt`` under the directory named by ``MAKEFUN_OUTPUT_DIR``
(falling back to ``/output``) and echoes the same line to stdout.
No network access, no randomness, standard library only.
"""

import os
import re
import sys
from pathlib import Path

ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
MAX_ENTRY_CHARS = 280

# A definite price call: "$" followed by a comma-grouped whole-dollar
# amount (e.g. $55,218). The stated forecast hour must also appear.
PRICE_PATTERN = re.compile(r"\$\d{1,3}(?:,\d{3})+(?!\d)")
STATED_HOUR = "21:00 WIB (14:00 UTC)"


def build_entry_text() -> str:
    """Return the forecast line.

    Reasoning behind the number: the 4 Dec sell-off bottomed at
    $50,819 against a $59,618 recovery high; the midpoint of that
    range is $55,218.5, rounded down to the $55,218 call, which
    also sits just below the $55,500 first resistance cap.
    """
    low = 50_819
    high = 59_618
    call_price = (low + high) // 2  # 55218

    sentences = [
        f"BTC ${call_price:,}, 21:00 WIB (14:00 UTC) 5 Dec 2026.",
        "$50,819 flush (-12%, $2.64B liquidated, $4.18B ETF outflows) "
        "spent sellers; shorts cover on thin Saturday book as 90k NFP "
        "vs 165k trims 9 Dec Fed hike odds.",
        f"Halfway to $59,618: ${call_price:,}, cap $55,500.",
        "Hot NFP or $50k close voids it.",
    ]
    return " ".join(sentences)


def validate_entry_text(text: str) -> None:
    """Gate-check the entry before it is written anywhere.

    Raises ValueError unless the text is valid UTF-8, between 1 and
    280 characters long, contains non-whitespace content, names a
    definite comma-grouped dollar price, states the forecast hour,
    and is cleanly single-spaced with no surrounding whitespace.
    """
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry is not encodable as UTF-8: {exc}") from exc
    if encoded.decode("utf-8") != text:
        raise ValueError("entry does not round-trip through UTF-8")

    if not 1 <= len(text) <= MAX_ENTRY_CHARS:
        raise ValueError(
            f"entry length {len(text)} is outside 1-{MAX_ENTRY_CHARS} chars"
        )

    if not text.strip():
        raise ValueError("entry must contain non-whitespace characters")

    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if "\n" in text or "\r" in text or "\t" in text:
        raise ValueError("entry must be a single line without tabs")

    if not PRICE_PATTERN.search(text):
        raise ValueError("entry must name a definite price like $55,218")
    if STATED_HOUR not in text:
        raise ValueError(f"entry must state the forecast hour {STATED_HOUR!r}")


def resolve_output_path() -> Path:
    """Locate entry.txt inside MAKEFUN_OUTPUT_DIR (default /output)."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    return Path(output_dir) / ENTRY_FILENAME


def write_entry(path: Path, text: str) -> None:
    """Write the entry text exactly, with no trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def main() -> int:
    entry = build_entry_text()
    try:
        validate_entry_text(entry)
    except ValueError as exc:
        print(f"entry rejected: {exc}", file=sys.stderr)
        return 1

    write_entry(resolve_output_path(), entry)
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
