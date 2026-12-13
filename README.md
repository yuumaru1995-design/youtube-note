# mytasks — YouTube動画をブログ記事にする

YouTubeのURLを貼るだけで、動画の内容を読みやすいブログ記事（です・ます調、2000〜5000字）にして、このリポジトリに保存します。

## 使い方

1. このリポジトリ（mytasks）を選んで、Claude Codeのセッションを始めます。
2. 記事にしたい動画のURLを貼ります（例: `https://www.youtube.com/watch?v=...`）。
3. Claudeが字幕を取得し、記事を書いて `articles/` フォルダに保存します。

字幕を自動で取得できなかったときは、Claudeが「字幕を貼ってください」とお願いします。
YouTubeで動画を開き、説明欄の下の「文字起こしを表示」から字幕をコピーして貼ってください。

## 中身

- `articles/` — 完成した記事
- `.claude/skills/kiji/SKILL.md` — 記事の書き方のルール（Claudeへの指示書）
- `scripts/get_transcript.py` — 字幕を取得するプログラム
- `scripts/count_chars.py` — 記事の文字数を数えるプログラム

## 記事一覧

