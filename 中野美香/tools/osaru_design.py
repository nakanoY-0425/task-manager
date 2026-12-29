#!/usr/bin/env python3
"""OSARU DESIGN 無料版（https://trial-osaru-design.pages.dev/）をClaudeが使うための道具。

おさるAI 2.0 特典300 の1つ（Webツール）。参考デザイン1,000点（11種類）から選び、
画像を作るAIに渡す制作指示文を、サイトと同じ組み立て方で作る。
- 参考の一覧・指示文の決まり文句は、毎回サイトから読み込み、指示文はサイト自身の組み立て処理を node で動かして作る
  （このリポジトリには写さない＝原本を配らない）。サイトの作りが変わって動かなくなったら、サイトを直接開く。
- 参考画像は手元（スクラッチ）に保存して見るだけ。配ったり、そのまま投稿に使ったりしない。

使い方:
  python3 -I osaru_design.py genres
  python3 -I osaru_design.py search --genre thumbnail --mood 女性的 --color pink --q 顔 --limit 10
  python3 -I osaru_design.py get thumbnail-081 -o /tmp/claude-0/.../scratchpad/osaru
  python3 -I osaru_design.py prompt --ref thumbnail-081 --genre sns --desc "目元のたるみのセルフケア" \
      --large "ほぐすのは「首」" --medium "目元のたるみ" --colors pink,white --person
  python3 -I osaru_design.py prompt --original --genre richmenu --desc "..." --mood 女性的
"""
import argparse, json, os, re, sys, urllib.parse, urllib.request

SITE = "https://trial-osaru-design.pages.dev/"
COLORS = {  # サイトの色の選択肢（名前→代表色）
    "red": ("赤", "#d43136"), "orange": ("オレンジ", "#f1832a"), "yellow": ("黄", "#f4d638"),
    "gold": ("ゴールド", "#bc973f"), "green": ("緑", "#369454"), "teal": ("青緑", "#169c96"),
    "cyan": ("水色", "#7dccec"), "blue": ("青", "#3272dc"), "navy": ("ネイビー", "#203559"),
    "purple": ("紫", "#9255b8"), "pink": ("ピンク", "#e67aa5"), "brown": ("茶", "#8b5e3b"),
    "beige": ("ベージュ", "#d5bca0"), "white": ("白", "#ffffff"), "gray": ("グレー", "#989ca2"),
    "black": ("黒", "#222427"),
}
_cache = {}

def fetch(path):
    if path in _cache:
        return _cache[path]
    req = urllib.request.Request(urllib.parse.urljoin(SITE, path), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    _cache[path] = data
    return data

def _js_object(src, name):
    i = src.index(name) + len(name)
    i = src.index("{", i)
    depth, j = 0, i
    for j, c in enumerate(src[i:], i):
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: break
    return src[i:j + 1]

def app():
    if "app" in _cache: return _cache["app"]
    html = fetch("").decode("utf-8", "ignore")
    js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    genres = json.loads(_js_object(js, "const GENRES="))
    moods = [m for m, _ in re.findall(r"\['([^']+)','(#[0-9a-f]{6})'\]", re.search(r"const MOODS=(\[.*?\]);", js).group(1))]
    _cache["app"] = dict(genres=genres, moods=moods)
    return _cache["app"]

def catalog():
    if "rows" in _cache: return _cache["rows"]
    s = fetch("source/runtime-catalog.js").decode("utf-8", "ignore")
    keys = json.loads(re.search(r"const keys=(\[.*?\]);", s).group(1))
    i = s.index("const rows=") + len("const rows=")
    depth = 0
    for j, c in enumerate(s[i:], i):
        if c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: break
    rows = [dict(zip(keys, r)) for r in json.loads(s[i:j + 1])]
    _cache["rows"] = rows
    return rows

def _rgb(h): return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
def _nearest(h):
    r = _rgb(h)
    return min(COLORS, key=lambda k: sum((a - b) ** 2 for a, b in zip(r, _rgb(COLORS[k][1]))))

def cmd_genres(a):
    A, rows = app(), catalog()
    for g, v in A["genres"].items():
        n = sum(1 for r in rows if r["genre"] == g)
        print(f"{g}\t{v['label']}（{v['sub']}）\t{v['size']}・{v['ratio']}\t{n}点")
    print("雰囲気:", " / ".join(A["moods"]))
    print("色:", " ".join(f"{k}={v[0]}" for k, v in COLORS.items()))

def cmd_search(a):
    rows = catalog()
    want = [c.strip() for c in (a.color or "").split(",") if c.strip()]
    out = []
    for r in rows:
        if a.genre and r["genre"] != a.genre: continue
        if a.mood and a.mood not in (r.get("moods") or [r["mood"]]): continue
        text = json.dumps(r, ensure_ascii=False)
        if a.q and not all(w in text for w in a.q.split()): continue
        score = 0
        if want:
            near = [_nearest(h) for h in (r.get("searchColors") or r["colors"])]
            score = sum(near.count(c) for c in want)
            if score == 0: continue
        out.append((score, r))
    out.sort(key=lambda x: -x[0])
    for score, r in out[: a.limit]:
        print(f"{r['id']}\t{r['genre']}\t{r['name']}｜{r['title']}｜{r['mood']}\t色:{' '.join(r['colors'])}\n    {r['tip']}")
    print(f"--- {len(out)}点が該当（{min(len(out), a.limit)}点を表示）")

def cmd_get(a):
    rows = {r["id"]: r for r in catalog()}
    os.makedirs(a.o, exist_ok=True)
    for rid in a.ids:
        r = rows[rid]
        p = os.path.join(a.o, r["file"])
        open(p, "wb").write(fetch(r["image"]))
        print(p)

def _slice(js, a, b):
    i = js.index(a)
    j = js.index(b, i)
    return js[i:j]

def cmd_prompt(a):
    """サイトの makePrompt() をそのまま node で動かして指示文を作る（決まり文句はリポジトリに写さない）。"""
    import subprocess, tempfile
    html = fetch("").decode("utf-8", "ignore")
    js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    cat = fetch("source/runtime-catalog.js").decode("utf-8", "ignore")
    try:
        parts = [
            _slice(js, "const GENRES=", "\n"),
            _slice(js, "const colorOptions=", "function normalizedRgb"),
            _slice(js, "const ordinaryById=", "const refLabel="),
            _slice(js, "function materialPrompt()", "function textField("),
            _slice(js, "function formatNote(", "function renderHandoff("),
        ]
    except ValueError:
        sys.exit("サイトの作りが変わったため、指示文を組み立てられませんでした。サイトを直接開いて作ってください。")
    cols = [c.strip() for c in (a.colors or "").split(",") if c.strip()]
    state = dict(genre=a.genre, mode="original" if a.original else "reference", roughCount=a.rough,
                 genreFields=dict(description=a.desc or "", large=a.large or "", medium=a.medium or "",
                                  small=a.small or "", motif=a.motif or "", autoCopy=bool(a.autocopy)),
                 colors=cols, mood=a.mood or "", details=a.details or "",
                 usePersonImage=bool(a.person), useOtherImages=bool(a.other), refId=a.ref or "")
    harness = ("const window={};const location={protocol:'file:',href:''};\n" + cat +
               "\nconst CATALOG=window.OsaruCatalogue.ordinary;\n" + "\n".join(parts) +
               "\nlet state=" + json.dumps(state, ensure_ascii=False) +
               ";\nconst out=makePrompt();if(!out){console.error('参考IDかジャンルが見つかりません');process.exit(1);}console.log(out);")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(harness)
    r = subprocess.run(["node", f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode:
        sys.exit(r.stderr.strip())
    print(r.stdout.rstrip())

def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("genres")
    s = sp.add_parser("search"); s.add_argument("--genre"); s.add_argument("--mood"); s.add_argument("--color", help="pink,white など。カンマ区切り"); s.add_argument("--q"); s.add_argument("--limit", type=int, default=15)
    g = sp.add_parser("get"); g.add_argument("ids", nargs="+"); g.add_argument("-o", required=True)
    q = sp.add_parser("prompt"); q.add_argument("--genre", required=True); q.add_argument("--ref"); q.add_argument("--original", action="store_true")
    for k in ("desc", "mood", "large", "medium", "small", "motif", "details", "colors"): q.add_argument("--" + k)
    q.add_argument("--rough", type=int, default=1, choices=[1, 3, 5, 10, 20]); q.add_argument("--person", action="store_true"); q.add_argument("--other", action="store_true"); q.add_argument("--autocopy", action="store_true")
    a = p.parse_args()
    if a.cmd == "prompt" and not a.original and not a.ref: p.error("--ref か --original のどちらかを指定")
    {"genres": cmd_genres, "search": cmd_search, "get": cmd_get, "prompt": cmd_prompt}[a.cmd](a)

if __name__ == "__main__":
    main()
