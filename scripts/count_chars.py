#!/usr/bin/env python3
"""Markdown記事の本文文字数（記号・見出し記号・リンクURL・空白を除く）を数えます。

使い方:
    python3 scripts/count_chars.py articles/記事.md
"""

import re
import sys
from pathlib import Path


def count(md: str) -> int:
    md = re.sub(r"^---\n.*?\n---\n", "", md, flags=re.S)  # 先頭の付帯情報
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)    # リンクは表示文字だけ
    md = re.sub(r"^\s*(#+|>|[-*+]|\d+\.)\s*", "", md, flags=re.M)
    md = re.sub(r"[*_`|]", "", md)
    md = re.sub(r"\s+", "", md)
    return len(md)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        print(f"{count(Path(p).read_text(encoding='utf-8'))}字\t{p}")
