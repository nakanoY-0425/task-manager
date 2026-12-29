# 水流さん共有用Googleドライブ｜同期対応表

> 作成：2026-11-15。裕貴さんの依頼「水流さんと常にナレッジを共有できるようにしたい」を受けて作成した、リポジトリ（正本）とGoogleドライブ（共有用の写し）の対応表。

## 運用ルール
- **正本はこのリポジトリ**（CLAUDE.md・`knowledge/`・`technical-materials/`）。Googleドライブ側は水流さんと読むための写し。
- このリポジトリのファイルを更新したら、**同じ作業の中で対応するGoogleドキュメントも更新する**。更新したら目次スプレッドシートの「最終更新日」も書き換える。
- **さらに毎回、ナレッジ全文スプレッドシート（Muse・AIが読む用）を作り直す**（2026-12-11、裕貴さんの指示。手順は下の「ナレッジ全文スプレッドシート」の項）。Googleドキュメント・目次・全文スプレッドシートの3つがそろって、更新の作業は完了とする。
- Googleドキュメントの更新は、Docs APIで該当箇所だけを書き換える（全文を作り直すとドキュメントのID・リンクが変わってしまうため、作り直しはしない）。
- 新しいナレッジファイルを作ったら、共有フォルダにGoogleドキュメントとして追加し、目次スプレッドシートに1行追加する。
- **ナレッジ全文スプレッドシート（Muse・AIが読む用、2026-12-11新設）**：https://docs.google.com/spreadsheets/d/13MdB7OcKh65Kpl-d4ICmy-ZO7pK-pzJmAYB9ZuUsU9M/edit 。裕貴さんのAI（Muse）はClaude Codeと直接つながらず、スプレッドシートしか読めないため、リポジトリの全ナレッジ（.md／.csv、アプリのREADMEは除く）の本文を1つに入れたもの。タブ：使い方／資料一覧／全文（1行＝1つの章・節、本文は1セル3万字までで分割）。**ナレッジを更新した作業の最後に作り直す**。手順：①`/usr/bin/python3 tools/build_knowledge_all_sheet.py <日付> <スクラッチパッド>/knowledge_all.xlsx`、②Googleドライブの create_file に sha256 のファイル参照で渡し、共有フォルダに一時ファイル（名前は「（Claudeが自動で消す一時ファイル・触らなくてOK）」）として変換アップロード、③Sheetsの copy_sheet_to_another_spreadsheet で3タブを上の固定IDのシートにコピー、④古い3タブを消してタブ名を「使い方／資料一覧／全文」に戻す、⑤一時ファイルをゴミ箱へ、⑥目次の最終更新日を更新。リンク（ID）を変えないため③④の方式にする（ドライブの接続では既存ファイルの中身を差し替えられない）。新しい資料を足したら`tools/knowledge_all_sheet_names.json`に「ドキュメントID→[カテゴリ, 資料名]」を1行足す。
- **Museからの受け渡しフォルダ（2026-12-11新設）**：https://drive.google.com/drive/folders/1Aim55Ji_CQjH1vLjR--FR14xLS9YGCFm （共有フォルダの中）。Museで作ったものはここに置いてもらい、Claudeは**作業を始めるたびにこのフォルダを確認**し、既存のナレッジと照らし合わせてから正本に取り込む。取り込んだものは`knowledge/muse-handoff-guide.md`末尾の「取り込み記録」に書く。中の「00_このフォルダの使い方（Museへ）」が対応するGoogleドキュメント。
- **技術教材の原本PDF（2026-12-11）**：共有フォルダ内「技術教材の原本PDF（プログラムA・B）」（https://drive.google.com/drive/folders/17TYMb2AdeBekiasESJbOFrFOIzNrxYHI）。プログラムA 1-1-1〜1-1-12とプログラムB 2-1-1（4分割）。各ファイルのリンクは`tools/technical_pdf_links.json`。ドライブの接続では1回に約7MBまでしか送れないため、大きいPDFはドライブの既存ファイルのコピーか分割で置く。
- 水流さんがGoogleドキュメント側で直接編集した場合は、その内容をリポジトリ側にも取り込む（取り込む前に既存の決定事項と矛盾しないか確認する）。

## 共有フォルダ・目次
- 共有フォルダ「トレーナー経営大学_ナレッジ共有」：https://drive.google.com/drive/folders/12RR4Usm8iaDHDl0IjdXBZ459ceJf2zm9 （水流さん＝編集者）
- 目次スプレッドシート「00_トレーナー経営大学｜ナレッジ目次（ここから開く）」：https://docs.google.com/spreadsheets/d/1HYBwJt3v_8E4VZPvKN7d182oka8KZztv-DBZgc3qOFs/edit
- このファイル自体のGoogleドキュメント版「共有ドライブの運用ルール・同期対応表」：16hJxmg3ow0sXo_MiWXxS2Gi17wCjr4uIophOXMXmmXs

## 対応表（リポジトリのファイル → GoogleドキュメントID）

### 共有フォルダ内（2026-11-15に新規作成）
| リポジトリ | GoogleドキュメントID |
|---|---|
| CLAUDE.md | 1RgUgitP5FzrpS-xRRfoaZvi9ea0F8dWfslKEULyndr4 |
| knowledge/5year-growth-roadmap-10oku.md | 1zF0z3mUBLXsAqnemTfaw_b3hsHOo7zxAismD9Wq3HF8 |
| knowledge/behavioral-design-knowledge.md | 1NrTmylmVOeyHLW4nHe_X-zu3UXtMiTye12fk4d5qGso |
| knowledge/client-training-knowledge-B.md | 1dMe0NE58_IN65mBxGhonbfctX9rWTgP147F0WkK6kZ4 |
| knowledge/coaching-closing-referral-knowledge.md | 1WJQgixfufEpTsmuHUX7im0awlwd5I3rVw8Esit0MvWc |
| knowledge/consultative-sales-manual.md | 1RLLCjRIV4UiBv9yTsGE__SD4mq1Ox4nC2XZqElq8tdw |
| knowledge/core-philosophy.md | 1Q0l6loDFQ8EUXi7Qbigzl3YUNitohdtFUxubdjXBM6c |
| knowledge/decision-making-protocol.md | 1si_U3DV7OiSlFOCiX6uzMaKDJlGGuI7Y1n9Zt1Q6qtY |
| knowledge/education-principles.md | 1LGOsdqJSmZkErhBlIYU0WnSr96LLDMll2eynlWlqTuc |
| knowledge/individual-consulting-product-design.md | 1cX_s_AVmftWt5qaJQJWaNIrXoFLthH5gz6NLS0PWTrk |
| knowledge/instagram-reel-advisor-feedback.md | 1Qkdiq8oR7aQmBLcTELVTSw-rDcguVvtegVMycLW4oMM |
| knowledge/ground-game-x-instagram-integrated-knowledge.md | 1fWs1sRWL5Xlyq1JENJVJmxAeEnlooRafuq7doAwUuy0 |
| knowledge/course-sales-future-strategy.md | 1fQ1d_o2UEx2AfcMYUcT2jUSVcWWi-S3v_8YBwDRZjLA |
| knowledge/systematization-framework.md | 1LG3lAtgaIhKfCWUTpx9ofMHZMAqCxaKba54Io3jBHf0 |
| technical-materials/master-knowledge-index.md | 1-YQZJ2-90Adf84j1IziA5mFQDZJupIxWmFveBHxgVII |
| knowledge/muse-handoff-guide.md | 1oqaI8v6pHoEUlSQfVjIYJKf1mCZsSdnEcPIp9LqvNlI |
| knowledge/ai-navigation-agents.md | 16pg5WYBfdsl4gwJZOqxry6rAmGmpvTogEnMSHlM6xfc |
| knowledge/discord-navi-setup-guide.md | 1X_1GUBZDIoQD0iSwJKOl5NPNKwwH2tYOxXep1EBIvow |
| knowledge/navi-business-judgment.md | 1vt8QNRLlGUw7axnYn3tSbPy25wQaP5OMxUfnXr5f-uY |
| knowledge/navi-judgment-patterns.md | 1t-0L5PGreHKSsPLjLuO9K_ksc3n21fF89YXW6JUAI0I |
| knowledge/ai-navi-proposal.md | 1xbn0t4mB_5p00VzYK5CDA9eopv0_GLZWa16ZWZDulf0 |
| knowledge/ai-navi-timely-guidance.md | 12eP_i3FPJNunbn84rUlWwMwh3Z0agPgjBwEI_Pv1jOg |
| knowledge/product-design-3plans.md | 1m47kgyVJp1xuZvegn0L64WV_aR50oVczYzyZWJzZMpA |
| knowledge/standard-prompts-15.md | 1Enxz8CNeddTXacvX6aY5HuGF1VEYwEQTBf-fVV9E-yg |
| knowledge/knowledge-force-overview.md | 1ZuAGH63dDjtAcy3502eIulTwjWclZDd-EhTnLwfiqq4 |
| knowledge/corporate-wellness-and-sns-plan.md | 1YGaZE4BrYBsr9fGeOqUsuKSDHLH5cd7liDbkVgqRghg |
| knowledge/pt-instagram-story-ideas.md | 1GZwzHWPL7dC3R8zxXIiXqpjrPqDWqKQHXYg9ihkqLWg |
| knowledge/pt-new-account-plan.md | 1M5OVNnEYqR7UWj57foZ0JDYTWc4fU0ZAvOlIbynR3Xc |
| knowledge/pt-talking-reels-1225-0104.md | 1pUmYYuPrZJ-DHSfP365Og8r3st87Y6e8kiIuY2zFIVw |
| knowledge/pt-captions-1225-0101.md | 12mf1zYkOfmbWFaw7xII2xIRkHa3PI2w1mY54uy4Olc0 |
| knowledge/reels-20-scripts-1225.md | 1owiOqMalqRdVoBlu7mriHGlpx0HkkD-umgjv-3irvqE |
| knowledge/reels-week1-scripts.md | 1UDq6FN1s8RHFBGEhx6OHeKQCuxrXT77tJukp19oePSc |
| knowledge/student-post-review-guide.md | 1n8nhjHTrXL1o7NVPy08i_zlGV3oMYms4Y-upsOetZVU |
| knowledge/post-edit-model-samples.md | 15Klf5015y0sAehvLy3i0yRmx9nzcnPUCLyLKieBUbkM |
| knowledge/slack-community-qa-knowledge.md | 1D1G2WUz7VrRKuu5JyyTvSdSJy1p-MfjtnNqH7Tyt1Jg |
| knowledge/intangible-product-design-knowledge.md | 1dPQIUcOZW0BQ8GP9JFNTH9T5AILB2byBB7NDKIhXNtE |
| knowledge/lp-consulting-knowledge.md | 1hj-foI1rMcz1d34CsuHTePBnuSYlvfTgFO5ImWEIk2U |
| knowledge/lp-pt-hybrid-knowledge.md | 1-vU76PVgVQfyX-L4_YIWOhD0OgRsSAotIlFFK9HpsFU |
| knowledge/lp-pt-offline-knowledge.md | 1GNid4Z0Xv_PTX7qGyDEeCf8yk1wWjMcuHBe8u3B6dY4 |
| knowledge/lp-pt-online-knowledge.md | 1XDjlXX0OUBroAREjwdJBAX1O71FsZypgsbKLU-ZAdoA |
| knowledge/marketing-hakase-feedback.md | 1YOTIz_2PaPsic1fP3ilv7yWxLWCVMWNjpqcUi0cWi8E |
| knowledge/osaru-insights.md | 1EqUpWj73T11-0lLzTt6Q0QEFhaYrKiQwFabs2Z21hqM |
| knowledge/other-business-engagements.md | 1Z45LO63kgwM4FcQhbAU6YyXsv3uyuo7d5vtrTUiLdIU |
| knowledge/sales-deck-latest.md | 1N-ixlkzhSLVMKRDSgUOZReRcv0r2jeyIwWkNLyx84BA |
| knowledge/outcome-philosophy.md | 1nsXOM4kJgrn-L4wLtZouV7_jNYM0m9PnFAey-_O-Yvw |
| knowledge/predicted-faq.md | 1jgcwNnNK_1pptmjojMSorvir3YDa53VcHtQorjg_qOU |
| knowledge/pricing-value-positioning-knowledge.md | 1oNuuRfr36Y09MPVmj04sjFU1EA-W30xVvSiO0Tew4UM |
| knowledge/program-goal-and-value.md | 1KaOnIrahvekQVLLSHPQN2zVIB_ZQ2PEXXy0lQLAxXBI |
| knowledge/project-execution-tracker.md | 1mddCkRDM1O3IsO9pfClqcazGa0WJV_duSOexFRF-im8 |
| knowledge/pt-coaching-marketing-knowledge.md | 1oHaB05DSHIgaPyPNl5mIMqj7mjBlfbZncHlC91l9mXE |
| knowledge/pt-customer-acquisition-strategy.md | 1CumxYlf1718EVjufkHM53zPZGfkYweP5x7A4nruC6sc |
| knowledge/sales-meeting-knowledge.md | 1S7hE0WQYti0aoTI1E1O_e7jmrB5HwRWAcUaI6d5Ym-s |
| knowledge/story-launch-script-7days.md | 1mdWhytZyRds1grhNDnQ8CPQIuGxvWBGkMHNxPcewuMU |
| knowledge/submission-worksheet-templates.md | 1fAB1kp8k17nD_kIM4QQAoYnVd66p10EatTH99fGbcV4 |
| knowledge/success-maximization-framework.md | 1tt5t3M_mUjjt1iFb6SxLzox8kQWseehCslgdNk4cBGA |
| knowledge/trainer-business-knowledge-A.md | 1q_LmuRFRI-m7whvCD9a7kFi9B_e64La1PZqZMoqRSdY |
| knowledge/trainer-consulting-master-knowledge.md | 1BLS4NEf-LDyW3abg_BTDTcECfgbA0jEGBTy5jHymrVI |
| knowledge/trainer-consulting-second-revenue-knowledge.md | 1bT1SzB8on30TF-hGMdrLb6Pcaq1_1Zf1wsRmKW8tQB4 |
| knowledge/trainer-keiei-daigaku-competitor-research.md | 1nqNop3CTNMg-8KewNGEL7HXNRtHkZE71oCIihmUqbak |
| knowledge/trainer-method-principles-knowledge.md | 19d_4_iyFy29ZBRJ7dRpQb5EuYjNucCqPqvtazSyplbg |
| knowledge/study-materials/instructor-task-guides.md | 1j_tajpCqyPA3cbqyWzVFYOp30O_mf1TF-scRt2xCE0o |
| knowledge/study-materials/curriculum-guide.md | 1ROc3LctGoJWbSUU1nbghCyZ7plhSByLrqHJWAiEbFrc |
| technical-materials/README.md | 15g3de-f1J9XcYXZYAgxX4gnPrzEDfbOKCorZlNsiVAM |
| technical-materials/curriculum_map.md | 1ITfMOx2oFbb0g0JJ7W55hUwHRE2o8CyqcWP8ktT3RIs |
| technical-materials/issues_for_review.md | 141wk8C-wKRYbmZ7aBdtmkwv77fKupfGu41BrJsAWpZQ |
| technical-materials/source_inventory.md | 1JXAeUhHZxfd-iFQvgNBtUIfXq95rpza3s1SCWP8zW9M |
| technical-materials/youtube-video-knowledge-package.md | 1DaZ6r9zDaeQw0hh3tK79gRbPbIA2ekSKjWrNJooe-3o |
| technical-materials/lectures/A1-neos-plus-personal-training-draft.md | 1UgOtwRzMDTeC_0OSub_O5GCjZrVaXfOVonKZvfeSWa0 |
| technical-materials/manual-resistance-system.md | 1aCMzRiOtmcS4S972KgVoorZ0PHeKF_VSYJ_IBq4feLM |
| technical-materials/navi-body-judgment.md | 1NxBf3Hef9Dglxvtro88EDlas7_cJaI5vKH_Ch_H1oyc |
| technical-materials/muscle-judgment-from-textbook.md | 1J0Cn-34oE92vNXvPDwKlNBHTmzFSVsL3qFiV-IueJjQ |

### 既存ドキュメント（2026-11-15に共有フォルダへ移動済み。以前は別の場所にあった）
| リポジトリ | GoogleドキュメントID |
|---|---|
| knowledge/ground-game-marketing-knowledge.md | 1DxKZ16G1gK8Jfa8Oa9FU0RUArjhvT3OIv0LbT57At04 |
| knowledge/youtube-agency-knowledge-package.md | 1bJZgxCVsFoLkDdWK7AmFQfOymttxHAEzxf3wYyPnFEI |
| knowledge/study-materials/chapter00.md | 1jdp6-QjCZ6gW6fgiFA68MEPrXchrSGoo956KvOW4hT8 |
| knowledge/study-materials/chapter01.md | 1uCyAx2XZB35ylm_R9alDxlpxyUwSalo8VqQjJE-jP4c |
| knowledge/study-materials/chapter02.md | 1LO7nKVCDR-BiYRXPoUV7QdZ452Fh-NQe-kouM3oD7Ls |
| knowledge/study-materials/chapter03.md | 1W-Je0mGsXT5nmeLqNHTM41kMaQN7mbb6o6ZNGKVp65A |
| knowledge/study-materials/chapter04.md | 1v6hrCZGA8rrgi2yB0xo68Hz4RaNy2hF9RMrfJhyR2VI |
| knowledge/study-materials/chapter05.md | 1FWr98hx7TRAV9NMgsnpsistQE3zH08cy4Jh3zOGaglA |
| knowledge/study-materials/chapter06.md | 1y5zFI4qH5uOkpFwDWCx-qCRomCemnLonH1SlqTSdt8k |
| knowledge/study-materials/chapter07.md | 1dzyAz7-LTxC1YYw5UrDXx7wcXNTwcC1Dyu4mblNi3bs |
| knowledge/study-materials/chapter08.md | 1boEqavYzr01rraHdn3Vwj-DU4O9_qOgyhxWXcnvHgkU |
| knowledge/study-materials/chapter09.md | 1L12bFdDYWmeATAwqLxw5TmYWjRN8I7XeHmlgZdE36h0 |
| knowledge/study-materials/chapter10.md | 1h2dY9qzjzj2z_Ams5BiG4caJGunh6T_Oh64qAdt4sWI |
| knowledge/photo-material-catalog.md | 1oNau2wTA-BLHdtz9RjYsN8ZOiAUwvk1GP6tX14kaxcY |

リポジトリにない（Googleドライブが正本の）資料：カリキュラム概要（16us48q5ylIbC4oFDCL16OeNpWi2otmeeJgF31NTdLtw）、売れるトレーナー経営者の教科書（19VbjKxaohAXwz2HKvbRdZE0_Fr6eqM_8sSyRJI6-c7k）、商品設計テンプレート（1Cv60-h69PuHRsh04NYRO2mD3NR9gZZHszNRkt0Pf4uc）、受講生ロードマップ12ヶ月版（1H0WRTtVM-mJOeFy-ruNN-MY1121PZJLY5dp0ePgbx3Y）、地上戦パートナー候補リスト（1AGWHAdYN00KFC_R4AJ-ooaz363BfUjcK75S5BzuixH8）、営業資料（スライド）最新版（1apveOHqHy8Q4bsau3nb8UUPrGI0x4kWULE2eyf43zAA、2026-11-15作成）、営業資料の修正指示v2（1kWvGRW9pw047rroNOq6TE2a0oCJJJhyVDb9DGEnVdTY）、営業資料 全スライド解説（13pN89Cqlpcj3316wojxYtB6hOoj_KjdVA3-_g3jEHw4）、提出用ワークシートのテンプレート9本（IDは`submission-worksheet-templates.md`参照）。

**2026-11-15：上記を含め、ナレッジ関連のGoogleドキュメント・スプレッドシートはすべて共有フォルダ「トレーナー経営大学_ナレッジ共有」の中に移動済み**（学習テキスト第0〜10章・地上戦ナレッジ・YouTube運用代行パッケージ・カリキュラム概要・教科書・商品設計テンプレート・受講生ロードマップ・地上戦パートナー候補リスト・修正指示v2・全スライド解説・ワークシート9本の計29件）。フォルダ内のファイルは水流さんに編集権限が自動で付く。フォルダ外に残っているのは、水流さん所有の元の営業資料38枚デッキ（16Lq9uWUx1Bnbp9kGqFte_7FZzqDKDQStdNE0hgY8dQs、こちらのアカウントでは移動不可）のみ。

### 2026-12-01追加
- パーソナルトレーナー向け 地上戦診断シート（旧名：7つの戦闘能力 診断シート、スプレッドシート）：1ESdnGMlcxqkkFqEZ34ySG-xiEKPhYwJIQAaoHz9Yq8g（対応する説明は knowledge/systematization-framework.md 11章）


## ナレッジフォースのナレッジボックスへの同期（2026-12-13追加）
- 置き場所：ナレッジフォース（トレーナー大学）の共有ナレッジボックス「00_最新ナレッジ（Claude Codeから自動同期）」。リポジトリのナレッジ（CLAUDE.md、knowledge/、technical-materials/ の.md。有料講座と原本の本文は除く）をそのまま写す。
- 手順：`/usr/bin/python3 tools/sync_kf_knowledge.py plan` → 出てきたファイルを kf_knowledge の create_upload（名前・要約・使う場面を付ける）→ 返ってきたURLへ curl で PUT → complete_upload → 前の写しがあれば delete_file → `done <path> <file_id> <sha256>` で記録 → `tools/kf_sync_map.json` をコミット。
- 保険：毎日19:46（日本時間）に予定タスク「ナレッジボックスの定期同期」がこのセッションに届き、同じ手順で差分を上げる。
- 過去の版：同期前からあった写しは消さずに残す（裕貴さん「今と過去の両方を残したい」）。一部は「99_過去の版（2026年11月14日〜12月1日・比べるとき用に残す）」に移した（03_章別教材〈講師用〉のフォルダごと、Instagramフォルダの4件、01_ナレッジの第10章の1件）。01_ナレッジ・04・05はフォルダ名に「※過去の版を含む」と付けた。00フォルダの写しは更新のたびに入れ替わるが、過去の版はGitHubの履歴に残る。

## 全文スプレッドシートを正本にする（2026-12-14、ゆうきさんの決定）
- ゆうきさんの決定（2026-12-14、「無理がないならAで」「うまいことやって」）：**ナレッジ全文スプレッドシートを正本にする。** 役割は、Museがナレッジ・情報を出す係（シートに直接書き足す）、Claude CodeはそれをもとにAIエージェントを作ったり大きな作業をしたりする係。
- それまで（2026-12-11〜12-14）は、リポジトリが正本でシートは毎回作り直す写しだった。そのままだとMuseの書き足しが作り直しで消えるため、次の仕組みに変えた。
  - **No.を固定**：Claudeの資料（リポジトリの .md と技術教材の原本の本文）のNo.は`tools/knowledge_sheet_numbers.json`で固定（1〜88は2026-12-14時点の並び）。Claudeが新しい資料を足すと、そのときのいちばん大きいNo.＋1になる。
  - **Museの行は消さない**：作り直すとき、Claudeの資料に無いNo.の行を「Museの追加分」として、今のシートからそのまま引き継ぐ。資料一覧に「入れた人」（Claude／Muse）の列を足した。
  - **言い方の直し**：体についての言い方の決まり（受講生の行為に「指圧」と書かない等）に合わない所は、`tools/muse_row_fixes.json`に「No.・元の文・直した文」を足すと、作り直すときにMuseの行にも当たる。
  - **作り直しの手順**：①Googleドライブの download_file_content で今のシートを xlsx で書き出す（exportMimeType = application/vnd.openxmlformats-officedocument.spreadsheetml.sheet）、②`/usr/bin/python3 tools/build_knowledge_all_sheet.py <日付> <書き出したxlsx> <スクラッチパッド>/knowledge_all.xlsx`、③〜⑥は上の「ナレッジ全文スプレッドシート」の項と同じ（一時ファイルにアップロード→3タブをコピー→古い3タブを消して名前を戻す→一時ファイルをゴミ箱へ）。②と③の間にMuseが書き足すと消えるので、③の直前に資料一覧のいちばん大きいNo.をもう一度確かめ、増えていたら①からやり直す。
  - **作業の始めに差分を読む**：資料一覧のいちばん大きいNo.を確かめ、`tools/sheet_read_state.json`の「前に読んだNo.」より大きい分だけ全文タブで読む。読んだら記録を更新する。中身が既存の決定事項と食い違うときは、ゆうきさんに確認する（No.が大きい方を新しい訂正として扱うのが基本）。
  - **ナレッジボックス**：作り直すとき、Museの追加分を`deliverables/sheet_muse_rows.md`（gitに入れない）にも書き出す。これを「00_最新ナレッジ」に「ナレッジ全文スプレッドシート｜Museの追加分（写し）」として上げ直す（記録は`tools/kf_sync_map.json`の`muse_rows`）。
- 2026-12-14に、MUSE_未取り込みタブにあった4件のうち3件（商品設計・プロンプト集・ナレッジフォースの概要）をリポジトリに取り込み、No.117〜119になった。残りの1件（標準装備と特典5つ）は商品設計の資料にまとめた。MUSE_未取り込みタブは消した。

## 全文スプレッドシートの「MUSE_未取り込み」タブ（2026-12-14追加・同日に役目を終えて削除）
- Museが「資料一覧」「全文」タブに直接書いた行のうち、まだ取り込んでいないもの（ゆうきの確認待ち）は「MUSE_未取り込み_資料一覧」「MUSE_未取り込み_全文」タブに移してある。作り直しで消すのは「使い方」「資料一覧」「全文」の3タブだけで、MUSE_・MR_・NAV_・DATA_のタブは残す。
- 受講生の記録の表「AIナビ 案内記録（受講生データ・非公開）」（https://docs.google.com/spreadsheets/d/1B4gKs6f1faCJu48jZy0slDB6ikz3BIXYx94mRkvTEec/edit）は共有フォルダにあるが、リポジトリと全文スプレッドシートには入れない。
