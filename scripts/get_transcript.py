#!/usr/bin/env python3
"""YouTube動画の字幕（トランスクリプト）と基本情報を取得して、テキストファイルに保存します。

使い方:
    python3 scripts/get_transcript.py <YouTubeのURL> [保存先フォルダ]

成功すると、保存先に transcript.txt（字幕本文）と info.json（タイトル・チャンネル名など）を作り、
最後の行に「OK」と表示します。
取得できなかった場合は、理由を表示して終了コード 2 で終わります
（YouTube側にロボットと判定された場合は「BLOCKED」と表示します）。
"""

import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

LANG_PRIORITY = ["ja", "ja-JP", "en", "en-US", "en-GB"]


def extract_video_id(url: str) -> str | None:
    """いろいろな形式のURLから11文字の動画IDを取り出す。"""
    url = url.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url
    parsed = urllib.parse.urlparse(url if "://" in url else "https://" + url)
    host = (parsed.hostname or "").lower()
    path = parsed.path
    if host.endswith("youtu.be"):
        cand = path.lstrip("/").split("/")[0]
    elif "youtube" in host:
        qs = urllib.parse.parse_qs(parsed.query)
        if "v" in qs:
            cand = qs["v"][0]
        else:
            m = re.match(r"/(?:shorts|live|embed|v)/([^/?#]+)", path)
            cand = m.group(1) if m else ""
    else:
        cand = ""
    return cand if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand or "") else None


def ensure_package(module: str, package: str) -> None:
    try:
        __import__(module)
    except ImportError:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q", package],
            check=True,
        )


def fetch_info(video_id: str) -> dict:
    """oEmbedでタイトルとチャンネル名を取る（失敗しても続行）。"""
    info = {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}"}
    try:
        q = urllib.parse.urlencode({"url": info["url"], "format": "json"})
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?{q}", timeout=20) as r:
            data = json.load(r)
        info["title"] = data.get("title")
        info["channel"] = data.get("author_name")
        info["channel_url"] = data.get("author_url")
    except Exception as e:  # noqa: BLE001
        info["info_error"] = f"{type(e).__name__}: {e}"[:300]
    return info


def fetch_transcript(video_id: str) -> tuple[list[dict], dict]:
    ensure_package("youtube_transcript_api", "youtube-transcript-api")
    from youtube_transcript_api import YouTubeTranscriptApi

    api = YouTubeTranscriptApi()
    tlist = api.list(video_id)
    available = list(tlist)
    # 手動字幕を優先し、なければ自動生成字幕。言語は日本語→英語→その他の順。
    chosen = None
    for generated in (False, True):
        for lang in LANG_PRIORITY:
            for t in available:
                if t.is_generated == generated and t.language_code == lang:
                    chosen = t
                    break
            if chosen:
                break
        if chosen:
            break
    if chosen is None and available:
        chosen = available[0]
    if chosen is None:
        raise RuntimeError("この動画には字幕がありません")
    fetched = chosen.fetch()
    snippets = [
        {"start": s.start, "duration": s.duration, "text": s.text} for s in fetched.snippets
    ]
    meta = {
        "language": chosen.language_code,
        "language_name": chosen.language,
        "auto_generated": chosen.is_generated,
        "available_languages": [
            f"{t.language_code}{' (自動)' if t.is_generated else ''}" for t in available
        ],
    }
    return snippets, meta


def fmt_time(sec: float) -> str:
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def build_text(snippets: list[dict]) -> str:
    """およそ1分ごとにタイムスタンプ付きの段落にまとめる。"""
    lines, buf, block_start = [], [], None
    for s in snippets:
        text = re.sub(r"\s+", " ", s["text"].replace("\n", " ")).strip()
        if not text or re.fullmatch(r"\[[^\]]*\]", text):  # [音楽] などは除く
            continue
        if block_start is None:
            block_start = s["start"]
        buf.append(text)
        if s["start"] - block_start >= 60:
            lines.append(f"[{fmt_time(block_start)}] " + " ".join(buf))
            buf, block_start = [], None
    if buf:
        lines.append(f"[{fmt_time(block_start or 0)}] " + " ".join(buf))
    return "\n\n".join(lines) + "\n"


def looks_blocked(err: Exception) -> bool:
    msg = f"{type(err).__name__} {err}".lower()
    keys = ["google.com/sorry", "requestblocked", "ipblocked", "429", "too many requests",
            "proxyerror", "captcha", "403"]
    return any(k in msg for k in keys)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    video_id = extract_video_id(sys.argv[1])
    if not video_id:
        print("ERROR: YouTubeのURLとして読み取れませんでした:", sys.argv[1])
        return 1
    out = Path(sys.argv[2] if len(sys.argv) > 2 else f"work/{video_id}")
    out.mkdir(parents=True, exist_ok=True)

    info = fetch_info(video_id)
    try:
        snippets, meta = fetch_transcript(video_id)
    except Exception as e:  # noqa: BLE001
        (out / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        if looks_blocked(e):
            print("BLOCKED: YouTubeがこの環境からのアクセスをロボットと判定して拒否しました。")
        else:
            print("ERROR: 字幕を取得できませんでした。")
        print(f"詳細: {type(e).__name__}: {str(e)[:500]}")
        return 2

    info.update(meta)
    if snippets:
        last = snippets[-1]
        info["duration_seconds"] = int(last["start"] + last["duration"])
        info["duration"] = fmt_time(info["duration_seconds"])
    text = build_text(snippets)
    info["transcript_chars"] = len(text)
    (out / "transcript.txt").write_text(text, encoding="utf-8")
    (out / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))
    print(f"字幕を保存しました: {out / 'transcript.txt'}")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
