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

    Reasoning behind the number (evidence as of 4 Dec 2026,
    ~16:10 UTC): Thursday 3 Dec was a capitulation bar on
    Binance (open $58,935, low $50,855, close $52,853). On
    Friday 4 Dec price swept that low to $50,100 on 43% of
    Thursday's low-hour volume and reclaimed it, with the
    12:00 UTC 4-hour close at $52,524 above the anchored
    VWAP from the low at $52,236. November payrolls then
    printed -6k against +86k consensus, trimming 2027 hike
    bets. The sweep-and-reclaim path points back to
    Thursday's close, $52,853, which is also the realized
    price zone (~$52,800); the call rounds that anchor to
    $52,850. One number, no cap hedge.
    """
    thursday_close = 52_853
    call_price = round(thursday_close, -1)  # 52850

    sentences = [
        f"BTC ${call_price:,}, 21:00 WIB (14:00 UTC) 5 Dec 2026.",
        "Fri swept $50,855 low to $50,100 on 43% vol and "
        "reclaimed, 4h close $52,524 over VWAP $52,236.",
        "Payrolls fell 6k vs +86k, trimming 2027 hike bets; "
        "shorts cover on thin Saturday trade to Thursday's "
        "$52,853 close.",
        "$50k close voids it.",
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
