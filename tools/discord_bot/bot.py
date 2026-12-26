"""Discord伴走ボット：質問に答える／タスクを知らせる／やり取りを記録する。
鍵は .env か環境変数にだけ入れる。コード・チャット・シートには書かない。"""
import asyncio, logging, os
from collections import OrderedDict, defaultdict
from datetime import datetime, time

import anthropic
import discord
from discord.ext import tasks

import core

log = logging.getLogger("bot")


def ids(name):
    return {int(x) for x in os.environ.get(name, "").replace(" ", "").split(",") if x}


MODEL = os.environ.get("LLM_MODEL", "claude-sonnet-5-6")
SHEET_ID = os.environ.get("SHEET_ID", "")
REMIND_CHANNEL = int(os.environ.get("REMIND_CHANNEL_ID") or 0)
CHANNELS = ids("ALLOWED_CHANNEL_IDS")   # 答えてよい部屋。空なら、どこでも答えない
ADMINS = ids("ADMIN_USER_IDS")          # !再索引 と !訂正 を使える人（中野）
USER_LIMIT = int(os.environ.get("DAILY_LIMIT_PER_USER", "20"))
TOTAL_LIMIT = int(os.environ.get("DAILY_LIMIT_TOTAL", "100"))
HOUR, MINUTE = map(int, os.environ.get("REMIND_TIME", "08:00").split(":"))


def fetch_tasks():
    import gspread
    gc = gspread.service_account(filename=os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"],
                                 scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"])
    return core.parse_tasks(gc.open_by_key(SHEET_ID).sheet1.get_all_values())


class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        # AIの返事に @everyone が混ざっても通知が飛ばないようにする
        super().__init__(intents=intents, allowed_mentions=discord.AllowedMentions.none())
        self.index = core.Index()
        self.llm = anthropic.AsyncAnthropic(timeout=90)
        self.answers = OrderedDict()   # ボットの返事のID → 記録（!訂正 がどの返事のことか分かるように）
        self.count, self.day = defaultdict(int), None

    async def setup_hook(self):
        if REMIND_CHANNEL and SHEET_ID:
            self.remind.start()

    async def on_ready(self):
        log.info("起動しました。ナレッジ %d かたまり", len(self.index.chunks))

    @tasks.loop(time=time(HOUR, MINUTE, tzinfo=core.JST))
    async def remind(self):
        text = await self.task_text()
        if text:
            await self.get_partial_messageable(REMIND_CHANNEL).send(text)

    async def task_text(self):
        if not SHEET_ID:
            return ""
        try:
            return core.summary(await asyncio.to_thread(fetch_tasks))
        except Exception:
            log.exception("タスク表を読めませんでした")
            return ""

    def over_limit(self, user_id):
        today = datetime.now(core.JST).date()
        if today != self.day:
            self.count.clear(); self.day = today
        if self.count[user_id] >= USER_LIMIT or self.count["all"] >= TOTAL_LIMIT:
            return True
        self.count[user_id] += 1; self.count["all"] += 1
        return False

    async def ask_llm(self, prompt):
        """(返事, 失敗の理由) を返す。"""
        try:
            r = await self.llm.beta.messages.create(
                model=MODEL, max_tokens=8000, system=core.persona(),
                output_config={"effort": "medium"},
                betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                messages=[{"role": "user", "content": prompt}])
        except anthropic.AuthenticationError:
            return "", "AIの鍵が正しくありません"
        except anthropic.RateLimitError:
            return "", "AIが混み合っています"
        except anthropic.APIStatusError as e:
            return "", f"AI側のエラー（{e.status_code}）"
        except anthropic.APIConnectionError:
            return "", "AIにつながりません"
        text = "".join(b.text for b in r.content if b.type == "text").strip()
        if r.stop_reason == "refusal" or not text:
            return "", "AIが答えを返しませんでした"
        return text, ""

    async def answer(self, msg, question):
        user = str(msg.author.id)
        if word := core.handoff_word(question):
            text = "これは中野本人が確認します。返事を待ってください。急ぐ体の不調は、先に医療機関に連絡してください。"
            rec = core.log_qa(question, text, [], user, kind=f"要対応（{word}）")
            await self.reply(msg, text, rec)
            return
        if self.over_limit(msg.author.id):
            await msg.reply("今日の質問の上限になりました。続きは明日か、中野に直接聞いてください。")
            return
        async with msg.channel.typing():
            hits = await asyncio.to_thread(self.index.search, question)
            text, err = await self.ask_llm(core.user_prompt(question, hits, await self.task_text()))
        if err:
            log.error("回答できませんでした: %s", err)
            await msg.reply(f"いま答えられません（{err}）。少し待ってもう一度聞いてください。")
            return
        rec = core.log_qa(question, text, [f"{h['source']}／{h['heading']}" for h in hits], user)
        await self.reply(msg, text, rec)

    async def reply(self, msg, text, rec):
        for i, part in enumerate(core.split_message(text)):
            sent = await (msg.channel.send(part) if i else msg.reply(part))
            self.answers[sent.id] = rec
        while len(self.answers) > 500:
            self.answers.popitem(last=False)

    async def on_message(self, msg):
        if msg.author.bot or msg.channel.id not in CHANNELS:
            return
        text, admin = msg.content.strip(), msg.author.id in ADMINS
        if text in ("!進捗", "!task", "次は？", "次は?"):
            await msg.reply(await self.task_text() or "タスク表を読めませんでした。")
        elif text.startswith("!訂正"):
            rec = self.answers.get(msg.reference.message_id) if msg.reference else None
            note = text[3:].strip()
            if not admin:
                await msg.reply("訂正できるのは中野だけです。")
            elif not rec or not note:
                await msg.reply("直したい回答に「返信」する形で「!訂正 正しい内容」と書いてください。")
            else:
                core.add_candidate(rec, note)
                await msg.reply("承認待ちに入れました。承認したものだけナレッジになります。")
        elif text == "!再索引":
            if admin:
                self.index = await asyncio.to_thread(core.Index)
                await msg.reply(f"読み直しました（{len(self.index.chunks)}かたまり）。")
        elif text.startswith("!ask ") or self.user in msg.mentions:
            q = text.removeprefix("!ask ")
            for form in (f"<@{self.user.id}>", f"<@!{self.user.id}>"):
                q = q.replace(form, "")
            if q.strip():
                await self.answer(msg, q.strip())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    Bot().run(os.environ["DISCORD_TOKEN"], log_handler=None)
