"""ナレッジ検索・タスク表の読み取り・記録（標準ライブラリだけ。Discordが無くても試せる）。"""
import json, math, os, re
from collections import Counter
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
JST = timezone(timedelta(hours=9))
DATA_DIR = os.environ.get("BOT_DATA_DIR", os.path.join(HERE, "data"))
KNOWLEDGE_DIR = os.environ.get("KNOWLEDGE_DIR", os.path.join(HERE, "knowledge"))
# AIが返事をせず中野へ回す言葉。HANDOFF_WORDS（カンマ区切り）で変えられる
HANDOFF = [w for w in os.environ.get(
    "HANDOFF_WORDS", "返金,解約,退会,請求,支払えない,訴え,強い痛み,しびれ,発熱,息苦しい").split(",") if w]


def persona():
    with open(os.path.join(HERE, "persona.md"), encoding="utf-8") as f:
        return f.read().strip()


# ---------- ナレッジ検索 ----------
def terms(text):
    """日本語は2文字ずつ、英数字は単語で切る。助詞だけ（ひらがな2文字）は数えない。"""
    text = text.lower()
    out = re.findall(r"[a-z0-9_]{2,}", text)
    for run in re.findall(r"[ぁ-んァ-ヶ一-龠々ー]+", text):
        out += [b for b in (run[i:i + 2] for i in range(len(run) - 1)) if not re.fullmatch(r"[ぁ-ん]{2}", b)]
    return out


class Index:
    def __init__(self, folder=KNOWLEDGE_DIR, max_chars=1200):
        self.chunks = []
        for root, _, files in os.walk(folder):
            for name in sorted(files):
                if name.lower().endswith((".md", ".txt")) and not name.startswith("README"):
                    path = os.path.join(root, name)
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        self._split(os.path.relpath(path, folder), f.read(), max_chars)
        self.tf = [Counter(terms(c["source"] + "\n" + c["heading"] + "\n" + c["text"])) for c in self.chunks]
        self.size = [sum(t.values()) or 1 for t in self.tf]
        self.avg = sum(self.size) / len(self.size) if self.size else 1
        self.df = Counter(k for t in self.tf for k in t)

    def _split(self, source, text, max_chars):
        head, buf, size = "", [], 0
        def flush():
            if "".join(buf).strip():
                self.chunks.append({"source": source, "heading": head, "text": "\n".join(buf)})
        for line in text.splitlines():
            if line.startswith("#") and buf or size + len(line) > max_chars and buf:
                flush(); buf, size = [], 0
            if line.startswith("#"):
                head = line.lstrip("# ").strip()
            buf.append(line); size += len(line)
        flush()

    def search(self, query, top_k=5):
        """BM25。どこにでも出る言葉は軽く、長いかたまりが有利にならないように数える。"""
        q, n, scored = set(terms(query)), len(self.chunks), []
        for c, tf, size in zip(self.chunks, self.tf, self.size):
            s = sum(math.log(1 + (n - self.df[t] + .5) / (self.df[t] + .5)) * tf[t] * 2.2
                    / (tf[t] + 1.2 * (.25 + .75 * size / self.avg)) for t in q if t in tf)
            if s:
                scored.append((s, c))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:top_k]]


# ---------- タスク表 ----------
def parse_tasks(rows):
    """見出しの行（「タスク番号」と「完了チェック」がある行）から列の場所を決めて読む。"""
    for i, r in enumerate(rows):
        cells = [str(c).strip() for c in r]
        if "タスク番号" in cells and "完了チェック" in cells:
            col = {k: cells.index(k) for k in ("タスク番号", "段階", "やること", "完了チェック")}
            break
    else:
        raise ValueError("タスク表に「タスク番号」「完了チェック」の見出しが見つかりません")
    out = []
    for r in rows[i + 1:]:
        r = [str(c).strip() for c in r] + [""] * len(cells)
        m = re.fullmatch(r"(?:No\.?\s*)?(\d+)", r[col["タスク番号"]])
        if m:
            out.append({"no": int(m[1]), "stage": r[col["段階"]], "title": r[col["やること"]],
                        "done": r[col["完了チェック"]].upper() in ("TRUE", "☑", "✓", "✅", "1", "済")})
    if not out:
        raise ValueError("タスク表からタスクを1件も読めませんでした")
    return out


def summary(tasks):
    todo = [t for t in tasks if not t["done"]]
    if not todo:
        return f"全{len(tasks)}タスク完了です。"
    t = todo[0]
    return (f"進捗 {len(tasks) - len(todo)}/{len(tasks)}\n今の段階：{t['stage']}\n"
            f"次にやること：No.{t['no']} {t['title']}")


# ---------- 質問の組み立てと記録 ----------
def handoff_word(question):
    return next((w for w in HANDOFF if w in question), None)


def user_prompt(question, hits, task_summary=""):
    refs = "\n\n".join(f"[{i}] {h['source']}／{h['heading']}\n{h['text']}" for i, h in enumerate(hits, 1))
    return (f"<ナレッジ抜粋>\n{refs or '（当てはまるナレッジなし）'}\n</ナレッジ抜粋>\n\n"
            f"<タスク状況>\n{task_summary or '（読めていない）'}\n</タスク状況>\n\n<質問>\n{question}\n</質問>")


def redact(text):
    """記録に連絡先・カード番号を残さない。名前までは自動で消せないので、部屋の決まりでも書かないようにする。"""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "［メール］", text)
    return re.sub(r"(?<!\d)(?:\d[ -]?){9,18}\d(?!\d)", "［番号］", text)


def _append(name, text):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, name), "a", encoding="utf-8") as f:
        f.write(text)


def log_qa(question, answer, sources, user="", kind="回答"):
    rec = {"ts": datetime.now(JST).isoformat(timespec="seconds"), "user": user, "kind": kind,
           "question": redact(question), "answer": redact(answer), "sources": sources}
    _append("qa_log.jsonl", json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def add_candidate(rec, note):
    """訂正を、元の質問・回答とセットで承認待ちに積む。knowledge/ には入れない。"""
    _append("knowledge_candidates.md",
            f"\n## [{datetime.now(JST):%Y-%m-%d %H:%M}] {rec['question']}\n\nAIの回答：{rec['answer']}\n\n"
            f"参照元：{'、'.join(rec['sources']) or 'なし'}\n\n訂正：{redact(note)}\n\n- [ ] 中野の承認（承認したものだけ knowledge/ に移して !再索引）\n")


def split_message(text, limit=1900):
    """Discordは1通2000字まで。途中で切り捨てず、改行の所で分ける。"""
    out = []
    while len(text) > limit:
        cut = text.rfind("\n", 1, limit)
        cut = cut if cut > 0 else limit
        out.append(text[:cut]); text = text[cut:].lstrip("\n")
    return out + ([text] if text else [])
