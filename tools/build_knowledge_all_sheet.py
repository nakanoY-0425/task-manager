# ナレッジ全文スプレッドシート（Muse・AIが読む用）を作る。使い方: /usr/bin/python3 tools/build_knowledge_all_sheet.py <日付> <出力先.xlsx>
# 資料名とカテゴリは tools/knowledge_all_sheet_names.json（GoogleドキュメントID→[カテゴリ, 資料名]）。新しい資料を足したらここにも1行足す。
import re, subprocess, sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
REPO='/home/user/task-manager'
# file -> docid
m={}
for line in open(REPO+'/knowledge/drive-sync-map.md',encoding='utf-8'):
    mm=re.match(r'\|\s*([\w\-/\.]+\.md)\s*\|\s*([\w\-]{20,})\s*\|',line)
    if mm: m[mm.group(1)]=mm.group(2)
m['knowledge/drive-sync-map.md']='16hJxmg3ow0sXo_MiWXxS2Gi17wCjr4uIophOXMXmmXs'
import json
toc=json.load(open(REPO+'/tools/knowledge_all_sheet_names.json',encoding='utf-8'))  # docid -> [cat,name]
files=subprocess.check_output(['git','-C',REPO,'-c','core.quotepath=off','ls-files'],text=True).split('\n')
files=[f for f in files if (f.endswith('.md') or f.endswith('.csv')) and f!='README.md' and not f.startswith('.claude/')]  # .claude/skills（QMPSS等の有料講座の中身）は共有シートに入れない
# 技術教材の原本の本文（PDFから取り出した文字）も入れる。誤りの直しは『原本の誤り・修正済み表現一覧』が正
TXT_DIR='technical-materials/source/extracted_text/'
txts=sorted([f for f in subprocess.check_output(['git','-C',REPO,'-c','core.quotepath=off','ls-files',TXT_DIR],text=True).split('\n') if f.endswith('.txt')],
            key=lambda f:[int(x) for x in re.match(r'.*?/(\d+)-(\d+)-(\d+)',f).groups()])
# order: by TOC order where available
order={d:i for i,d in enumerate(toc.keys())}
def key(f):
    d=m.get(f); return (order.get(d,999), f)
files.sort(key=key)
LIMIT=30000
wb=Workbook()
ws0=wb.active; ws0.title='使い方'
ws1=wb.create_sheet('資料一覧'); ws2=wb.create_sheet('全文')
hdr=Font(name='Arial',bold=True); base=Font(name='Arial')
fill=PatternFill('solid',fgColor='DDEBF7')
ws2.append(['No','カテゴリ','資料名','見出し（章・節）','分割','本文'])
ws1.append(['No','カテゴリ','資料名','全文タブの行','文字数','Googleドキュメント'])
row=2; total=0
for i,f in enumerate(files,1):
    d=m.get(f)
    text=open(REPO+'/'+f,encoding='utf-8').read()
    if d in toc: cat,name=toc[d]
    else:
        # 名前一覧にまだない資料も必ず入れる（英語のファイル名ではなく、本文の最初の見出しを資料名にする）
        h=next((l.lstrip('#').strip() for l in text.splitlines() if l.startswith('#')),f.split('/')[-1])
        cat,name='（新規・分類待ち）',h
        print('名前一覧にない資料:',f,file=sys.stderr)
    # split at ## headings (level 1-2)
    parts=re.split(r'(?m)^(?=#{1,2} )',text)
    parts=[p for p in parts if p.strip()]
    start=row
    for p in parts:
        first=p.strip().split('\n',1)[0]
        head=first.lstrip('#').strip() if first.startswith('#') else '（冒頭）'
        chunks=[p[k:k+LIMIT] for k in range(0,len(p),LIMIT)]
        for j,c in enumerate(chunks,1):
            ws2.append([i,cat,name,head[:200],f'{j}/{len(chunks)}' if len(chunks)>1 else '',c])
            row+=1
    total+=len(text)
    url=f'https://docs.google.com/document/d/{d}/edit' if d else ''
    ws1.append([i,cat,name,f'{start}〜{row-1}',len(text),url])
import unicodedata
NOTE='【注意】これは原本PDFから取り出した文字をそのまま入れたものです。原本には誤り（筋肉名・グルカゴンの説明・てこの分類など）があり、正しい表現は「原本の誤り・修正済み表現一覧」が正です。「1セットで3セットの効果」などの効果の言い方は未検証で、外に出すときは使いません。\n\n'
for f in txts:
    i+=1
    base=f.split('/')[-1][:-4]
    mm=re.match(r'(\d+-\d+-\d+).*?「(.+?)」',base)
    prog='プログラムA' if base.startswith('1-') else 'プログラムB'
    name=f'{prog} {mm.group(1)}「{mm.group(2)}」（原本の本文）'
    cat='9. 技術教材（原本の本文）'
    from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
    text=ILLEGAL_CHARACTERS_RE.sub('\n',unicodedata.normalize('NFKC',open(REPO+'/'+f,encoding='utf-8').read()))
    start=row
    chunks=[text[k:k+LIMIT] for k in range(0,len(text),LIMIT)]
    for j,c in enumerate(chunks,1):
        ws2.append([i,cat,name,'原本の本文',f'{j}/{len(chunks)}' if len(chunks)>1 else '',(NOTE if j==1 else '')+c])
        row+=1
    total+=len(text)
    links=json.load(open(REPO+'/tools/technical_pdf_links.json',encoding='utf-8'))
    ws1.append([i,cat,name,f'{start}〜{row-1}',len(text),'原本PDF：'+links.get(mm.group(1),links['folder'])])
    files.append(f)
for ws in (ws1,ws2):
    for c in ws[1]: c.font=hdr; c.fill=fill
    ws.freeze_panes='A2'
for r in ws2.iter_rows(min_row=2):
    for c in r: c.font=base; c.alignment=Alignment(vertical='top',wrap_text=(c.column==6))
for r in ws1.iter_rows(min_row=2):
    for c in r: c.font=base
for col,w in zip('ABCDEF',[6,18,40,40,8,120]): ws2.column_dimensions[col].width=w
for col,w in zip('ABCDEF',[6,18,50,14,10,70]): ws1.column_dimensions[col].width=w
today=sys.argv[1]
lines=[
 'トレーナー経営大学｜ナレッジ全文（Muse・AIが読む用）',
 f'最終更新：{today}',
 '',
 'このスプレッドシートは、Claude側のナレッジ（正本）の本文を、すべてそのまま入れたものです。',
 '人が読むときは目次スプレッドシートからGoogleドキュメントを開く方が読みやすいです。こちらはAI（Muse等）が読む用です。',
 '',
 '【タブの使い方】',
 '・資料一覧：資料ごとに、全文タブの何行目から何行目に入っているかを書いています。',
 '・全文：1行＝1つの章・節。F列が本文です。長い節は分割して複数行に入れています（E列に 1/2 のように表示）。',
 '',
 '【注意】',
 '・正本はClaude側です。ナレッジを更新したら、このシートも作り直して差し替えます（リンクは同じまま）。',
 '・このシートを直接書き換えても、Claude側には反映されません。直したいことはClaudeに伝えてください。',
 '・「（Claudeの見立て）」「判断待ち」と書かれた部分は、確定した方針ではありません。',
 '・技術教材（プログラムA 1-1-1〜1-1-12、プログラムB 2-1-1）は、原本PDFの本文も入っています（カテゴリ「9. 技術教材（原本の本文）」）。原本には誤りがあるため、正しい表現は「原本の誤り・修正済み表現一覧」を優先してください。',
 f'・資料数：{len(files)}　本文の文字数：約{total:,}文字',
]
for l in lines: ws0.append([l])
ws0['A1'].font=Font(name='Arial',bold=True,size=14)
for r in ws0.iter_rows(min_row=2):
    for c in r: c.font=base
ws0.column_dimensions['A'].width=120
wb.save(sys.argv[2] if len(sys.argv)>2 else 'knowledge_all.xlsx')
print(len(files), row-1, total)
