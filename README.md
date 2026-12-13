# youtube-note — YouTube動画をブログ記事にする

YouTubeのURLを貼るだけで、動画の内容を読みやすいブログ記事（です・ます調、2000〜8000字）にして、このリポジトリに保存します。

## 最初の準備（パソコンで1回だけ）

YouTubeはクラウドのサーバーからの字幕取得を止めることがあるため、ご自分のパソコンで動かすのがおすすめです。

1. https://claude.ai/download からClaudeデスクトップアプリを入れて、ログインします。
2. アプリの「Code」から、パソコン上で動くセッションを始めます。作業場所には、たとえば「書類」の中に作った「youtube-note」フォルダを選びます。
3. 最初に次の文を送ります。必要なソフトの準備はClaudeが案内します。
   > https://github.com/yuumaru1995-design/youtube-note をこのフォルダに用意して、YouTube記事化アプリを使えるようにしてください。

## 使い方

1. 上のフォルダでClaude Codeのセッションを開きます。
2. 記事にしたい動画のURLを貼ります（例: `https://www.youtube.com/watch?v=...`）。
3. Claudeが字幕を取得し、記事を書いて `articles/` フォルダに保存し、GitHubに反映します。

字幕を自動で取得できなかったときは、Claudeが「字幕を貼ってください」とお願いします。
YouTubeで動画を開き、説明欄の下の「文字起こしを表示」から字幕をコピーして貼ってください。

## 中身

- `articles/` — 完成した記事
- `.claude/skills/kiji/SKILL.md` — 記事の書き方のルール（Claudeへの指示書）
- `scripts/get_transcript.py` — 字幕を取得するプログラム
- `scripts/count_chars.py` — 記事の文字数を数えるプログラム

## 記事一覧

- 2026-12-13 [「AIっぽいLP」はなぜできるのか――12の特徴と、プロ級のページを一発で作るためのルールの渡し方](articles/2026-12-13_lp-without-ai-look.md)
- 2026-12-13 [新しくなったClaudeデスクトップ完全ガイド――必須の初期設定から、AIを「自分専用の右腕」に育てる方法まで](articles/2026-12-13_claude-desktop-complete-guide.md)
- 2026-12-13 [初心者でも迷わない Claude Codeのインストール手順と安全な使い方（Mac・Windows対応）](articles/2026-12-13_claude-code-setup.md)
- 2026-12-13 [Claude Codeは「フォルダー階層」が命――性能を引き出すための整理術](articles/2026-12-13_claude-code-folder-structure.md)
- 2026-12-13 [Webのチャットから「デスクトップ型AI」へ――Claude Codeの力を引き出す「ハーネス」という考え方](articles/2026-12-13_why-desktop-ai-agent.md)
- 2026-12-13 [Claude Codeで「自分専用のAIエージェント」を育てる入門ガイド](articles/2026-12-13_claude-code-beginner-guide.md)
