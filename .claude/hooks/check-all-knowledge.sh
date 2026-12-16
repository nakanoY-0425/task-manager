#!/bin/bash
# 毎回のメッセージで、答える前にすべてのナレッジを確かめることを思い出させる（2026-12-16、ゆうきさんの指示）
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"【毎回必須・ゆうきさんの指示（2026-12-16）】答える前・作る前に、必ずすべてのナレッジを確認してから判断する。\n1. リポジトリ全体を grep（CLAUDE.md の索引、knowledge/、technical-materials/、中野美香/）。\n2. 全文スプレッドシート（13MdB7OcKh65Kpl-d4ICmy-ZO7pK-pzJmAYB9ZuUsU9M）の資料一覧とタブを、tools/sheet_read_state.json と比べて増えた分を確認。関係する行は本文も読む。\n3. ナレッジフォースのナレッジボックス（インスタなら『Instagram運用ナレッジ』4bcad982-9549-48de-9107-e2d2d4705448 ほか関係ファイル）。\n4. 制作物（インスタ・LINE・LP・特典・資料）は該当する QMPSS スキル（.claude/skills/qmpss-*）を Skill で開き、チェックどおりに作る。\n5. 答えの最初に「確認したナレッジ・スキル」と「チェックの結果」を書く。ナレッジにない部分は『ナレッジ外』と分けて書き、勝手に一般論で作らない。\n小さな直し・確認だけの質問でも省略しない。"}}
JSON
