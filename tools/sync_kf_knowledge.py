# ナレッジフォース（KF）の共有ナレッジボックスに、このリポジトリのナレッジ（正本）の写しを置くための準備スクリプト。
# KFへの書き込み自体は Claude が KF の MCP（kf_knowledge）で行う。このスクリプトは「どれを上げ直すか」と「付ける名前・要約」を出し、上げた結果を記録するだけ。
#
# 使い方:
#   /usr/bin/python3 tools/sync_kf_knowledge.py plan            … 上げ直しが要るファイルの一覧（JSON）を出す
#   /usr/bin/python3 tools/sync_kf_knowledge.py done <path> <kf_file_id> <sha256>   … 上げ終わったファイルを記録する
#
# 手順（Claude向け）:
#   1. plan で一覧を出す（中身が変わったファイルと、まだ上げていないファイルだけが出る）
#   2. 1件ずつ kf_knowledge create_upload（filename・content_type・size_bytes・front_matter・folder_id）
#      → 返ってきた URL へ curl で PUT（Content-Type を同じにする）→ complete_upload
#   3. 前に上げた写し（old_file_id）があれば kf_knowledge delete_file で消す（Claudeが作った写しなので消してよい）。
#      delete_file と update_file は If-Match（etag）が要る。etag は取り込み後に変わるので、list_files（folder_id 指定）で今の値を見てから渡す。
#      update_file は応答に本文全体が返って重いので、古い写しの移動には使わない。
#   4. done で記録 → tools/kf_sync_map.json をコミット
# 有料講座（.claude/skills の QMPSS など）は上げない。技術教材の原本の本文（source/）も上げない。
import hashlib, json, os, re, subprocess, sys

REPO = '/home/user/task-manager'
MAP = REPO + '/tools/kf_sync_map.json'
FOLDER_ID = '8bc1cf99-f186-4e4f-bfb2-59668aa401d0'  # 「00_最新ナレッジ（Claude Codeから自動同期）」フォルダ


def load_map():
    if os.path.exists(MAP):
        return json.load(open(MAP, encoding='utf-8'))
    return {'folder_id': FOLDER_ID, 'files': {}}


def target_files():
    out = subprocess.check_output(['git', '-C', REPO, '-c', 'core.quotepath=off', 'ls-files'], text=True).split('\n')
    return [f for f in out if f.endswith('.md') and f != 'README.md'
            and not f.startswith('.claude/') and not f.startswith('tools/') and not f.startswith('中野美香/') and '/source/' not in f]


def names():
    # Googleドキュメントの対応表（ファイル→ドキュメントID）と、資料名の一覧（ドキュメントID→[カテゴリ, 資料名]）
    m = {}
    for line in open(REPO + '/knowledge/drive-sync-map.md', encoding='utf-8'):
        mm = re.match(r'\|\s*([\w\-/\.]+\.md)\s*\|\s*([\w\-]{20,})\s*\|', line)
        if mm:
            m[mm.group(1)] = mm.group(2)
    m['knowledge/drive-sync-map.md'] = '16hJxmg3ow0sXo_MiWXxS2Gi17wCjr4uIophOXMXmmXs'
    toc = json.load(open(REPO + '/tools/knowledge_all_sheet_names.json', encoding='utf-8'))
    return m, toc


def index_summaries():
    # CLAUDE.md の索引の1行説明（- `path` … 説明）
    s = {}
    for line in open(REPO + '/CLAUDE.md', encoding='utf-8'):
        mm = re.match(r'- `([\w\-/\.]+\.md)`\s*…\s*(.+)', line.strip())
        if mm and mm.group(1) not in s:
            s[mm.group(1)] = mm.group(2)
    return s


def plain(t):
    return re.sub(r'`[\w\-/\.]+\.md`', '', t).replace('**', '').strip()


def front_matter(f, text, m, toc, summ):
    d = m.get(f)
    if f == 'CLAUDE.md':
        cat, name = '0. 索引', '事業ナレッジベースの索引と決定事項（CLAUDE.md）'
    elif d in toc:
        cat, name = toc[d]
    else:
        cat = '（分類待ち）'
        name = next((l.lstrip('#').strip() for l in text.splitlines() if l.startswith('#')), f.split('/')[-1])
    if f == 'CLAUDE.md':
        summary = ('裕貴さんの事業（トレーナー経営大学・PT事業など）の最上位の決定事項・方針・各ナレッジの索引。'
                   'Claudeの役割、最上位の目的（受講生の成果、最短で1億・次に10億）、仕組み化、教え方の核、価格・特典・募集対象、'
                   '4大商品モデル、更新履歴。迷ったらまずここを読む。')
    else:
        summary = plain(summ.get(f, '')) or plain(next((p for p in text.split('\n\n') if p.strip() and not p.startswith('#')), name))
    summary = f'[{cat}] ' + summary
    if len(summary) > 120:  # 長いと探しにくいので、120字前後の文の区切りで切る
        cut = summary.rfind('。', 0, 120)
        summary = summary[:cut + 1] if cut > 40 else summary[:120] + '…'
    trigger = f'「{name}」を確認するとき。正本（Claude Code）の最新の写し。古い写しより優先。'
    return {'name': name[:200], 'summary': summary[:1000], 'trigger': trigger[:500]}


def safe_filename(name):
    n = re.sub(r'[\\/:*?"<>|\n]', '・', name).strip()
    return (n[:280] or 'ナレッジ') + '.md'


def plan():
    mp = load_map()
    m, toc = names()
    summ = index_summaries()
    items = []
    for f in target_files():
        b = open(REPO + '/' + f, 'rb').read()
        sha = hashlib.sha256(b).hexdigest()
        prev = mp['files'].get(f)
        if prev and prev.get('sha256') == sha:
            continue
        text = b.decode('utf-8')
        fm = front_matter(f, text, m, toc, summ)
        items.append({'path': f, 'abs': REPO + '/' + f, 'filename': safe_filename(fm['name']),
                      'content_type': 'text/markdown', 'size_bytes': len(b), 'sha256': sha,
                      'front_matter': fm, 'folder_id': mp['folder_id'],
                      'old_file_id': prev.get('file_id') if prev else None})
    gone = [f for f in mp['files'] if f not in target_files()]
    print(json.dumps({'upload': items, 'removed_from_repo': gone}, ensure_ascii=False, indent=1))


def done(path, file_id, sha):
    mp = load_map()
    mp['files'][path] = {'file_id': file_id, 'sha256': sha}
    json.dump(mp, open(MAP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    if sys.argv[1] == 'plan':
        plan()
    elif sys.argv[1] == 'done':
        done(*sys.argv[2:5])
