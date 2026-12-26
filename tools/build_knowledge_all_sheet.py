# ナレッジ全文スプレッドシート（正本・Museと共用）を作り直す。
# 使い方: /usr/bin/python3 tools/build_knowledge_all_sheet.py <日付> <今のシートを書き出したxlsx> <出力先.xlsx>
#
# 2026-12-14から、このスプレッドシートが正本（ゆうきさんの決定）。Museは「全文」「資料一覧」の最後に新しいNo.で直接書き足す。
# Claudeの資料（このリポジトリの .md と技術教材の原本の本文）は、決まったNo.（tools/knowledge_sheet_numbers.json）でこのスクリプトが入れ直す。
# Claudeの資料に無いNo.の行は「Museの追加分」として、今のシートからそのまま引き継ぐ（消さない）。
# tools/muse_row_fixes.json にある言い方の直し（体についての言い方の決まりなど）だけ、Museの行にも当てる。
# Museの追加分は deliverables/sheet_muse_rows.md にも書き出す（ナレッジフォースのナレッジボックスに上げる用。gitには入れない）。
import re, subprocess, sys, json, unicodedata, os
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
REPO='/home/user/task-manager'
NUMS=REPO+'/tools/knowledge_sheet_numbers.json'
FIXES=REPO+'/tools/muse_row_fixes.json'
LIMIT=30000
today, cur_xlsx, out_xlsx = sys.argv[1], sys.argv[2], sys.argv[3]

# ---- Claudeの資料 ----
m={}
for line in open(REPO+'/knowledge/drive-sync-map.md',encoding='utf-8'):
    mm=re.match(r'\|\s*([\w\-/\.]+\.md)\s*\|\s*([\w\-]{20,})\s*\|',line)
    if mm: m[mm.group(1)]=mm.group(2)
m['knowledge/drive-sync-map.md']='16hJxmg3ow0sXo_MiWXxS2Gi17wCjr4uIophOXMXmmXs'
toc=json.load(open(REPO+'/tools/knowledge_all_sheet_names.json',encoding='utf-8'))  # docid -> [cat,name]
ls=lambda p='': subprocess.check_output(['git','-C',REPO,'-c','core.quotepath=off','ls-files']+([p] if p else []),text=True).split('\n')
files=[f for f in ls() if (f.endswith('.md') or f.endswith('.csv')) and f!='README.md' and not f.startswith('.claude/') and not f.startswith('tools/') and not f.startswith('中野美香/')]  # .claude/skills（有料講座）は入れない
TXT_DIR='technical-materials/source/extracted_text/'
txts=sorted([f for f in ls(TXT_DIR) if f.endswith('.txt')], key=lambda f:[int(x) for x in re.match(r'.*?/(\d+)-(\d+)-(\d+)',f).groups()])
order={d:i for i,d in enumerate(toc.keys())}
files.sort(key=lambda f:(order.get(m.get(f),999),f))

# ---- 今のシート（Museの追加分を拾う） ----
wb0=openpyxl.load_workbook(cur_xlsx,read_only=True)
def num(v):
    try: return int(float(v))
    except: return None
cur_rows=[r for r in wb0['全文'].iter_rows(min_row=2,values_only=True) if r and num(r[0]) is not None]
cur_index={}
for r in wb0['資料一覧'].iter_rows(min_row=2,values_only=True):
    if r and num(r[0]) is not None: cur_index[num(r[0])]=r
nums=json.load(open(NUMS,encoding='utf-8')) if os.path.exists(NUMS) else {}
claude_nos=set(nums.values())
muse_rows=[r for r in cur_rows if num(r[0]) not in claude_nos]
all_nos=claude_nos|{num(r[0]) for r in muse_rows}
nxt=max(all_nos|{0})+1
new_claude=[]
for f in files+txts:
    if f not in nums:
        nums[f]=nxt; new_claude.append((nxt,f)); nxt+=1
gone=[f for f in nums if f not in files+txts]  # リポジトリから消えた資料はNo.を空けたままにする
json.dump(nums,open(NUMS,'w',encoding='utf-8'),ensure_ascii=False,indent=1)

fixes=json.load(open(FIXES,encoding='utf-8')) if os.path.exists(FIXES) else []
fixlog=[]
def fix(no,text):
    for fx in fixes:
        if fx['no']==no and fx['old'] in (text or ''):
            text=text.replace(fx['old'],fx['new']); fixlog.append(no)
    return text

# ---- 行を組み立てる（No.の順） ----
items=[]  # (no, kind, payload)
for f in files: items.append((nums[f],'md',f))
for f in txts: items.append((nums[f],'txt',f))
for r in muse_rows: items.append((num(r[0]),'muse',r))
items.sort(key=lambda x:x[0])
wb=Workbook(); ws0=wb.active; ws0.title='使い方'
ws1=wb.create_sheet('資料一覧'); ws2=wb.create_sheet('全文')
hdr=Font(name='Arial',bold=True); base=Font(name='Arial'); fill=PatternFill('solid',fgColor='DDEBF7')
ws2.append(['No','カテゴリ','資料名','見出し（章・節）','分割','本文'])
ws1.append(['No','カテゴリ','資料名','全文タブの行','文字数','Googleドキュメント','入れた人'])
NOTE='【注意】これは原本PDFから取り出した文字をそのまま入れたものです。原本には誤り（筋肉名・グルカゴンの説明・てこの分類など）があり、正しい表現は「原本の誤り・修正済み表現一覧」が正です。「1セットで3セットの効果」などの効果の言い方は未検証で、外に出すときは使いません。\n\n'
links=json.load(open(REPO+'/tools/technical_pdf_links.json',encoding='utf-8'))
row=2; total=0; ndocs=0; muse_md=[]
groups={}
for no,kind,p in items: groups.setdefault(no,[]).append((kind,p))
for no in sorted(groups):
    start=row; ndocs+=1
    kind=groups[no][0][0]
    if kind=='md':
        f=groups[no][0][1]; d=m.get(f); text=open(REPO+'/'+f,encoding='utf-8').read()
        if d in toc: cat,name=toc[d]
        else:
            cat,name='（新規・分類待ち）',next((l.lstrip('#').strip() for l in text.splitlines() if l.startswith('#')),f.split('/')[-1])
            print('名前一覧にない資料:',f,file=sys.stderr)
        for part in [p for p in re.split(r'(?m)^(?=#{1,2} )',text) if p.strip()]:
            first=part.strip().split('\n',1)[0]
            head=first.lstrip('#').strip() if first.startswith('#') else '（冒頭）'
            ch=[part[k:k+LIMIT] for k in range(0,len(part),LIMIT)]
            for j,c in enumerate(ch,1):
                ws2.append([no,cat,name,head[:200],f'{j}/{len(ch)}' if len(ch)>1 else '',c]); row+=1
        total+=len(text)
        ws1.append([no,cat,name,f'{start}〜{row-1}',len(text),f'https://docs.google.com/document/d/{d}/edit' if d else '','Claude'])
    elif kind=='txt':
        f=groups[no][0][1]; b=f.split('/')[-1][:-4]
        mm=re.match(r'(\d+-\d+-\d+).*?「(.+?)」',b)
        name=f'{"プログラムA" if b.startswith("1-") else "プログラムB"} {mm.group(1)}「{mm.group(2)}」（原本の本文）'; cat='9. 技術教材（原本の本文）'
        text=ILLEGAL_CHARACTERS_RE.sub('\n',unicodedata.normalize('NFKC',open(REPO+'/'+f,encoding='utf-8').read()))
        ch=[text[k:k+LIMIT] for k in range(0,len(text),LIMIT)]
        for j,c in enumerate(ch,1):
            ws2.append([no,cat,name,'原本の本文',f'{j}/{len(ch)}' if len(ch)>1 else '',(NOTE if j==1 else '')+c]); row+=1
        total+=len(text)
        ws1.append([no,cat,name,f'{start}〜{row-1}',len(text),'原本PDF：'+links.get(mm.group(1),links['folder']),'Claude'])
    else:
        rows=[p for k,p in groups[no]]
        n=0
        for r in rows:
            r=list(r)+['']*(6-len(r)); body=fix(no,r[5] or '')
            ws2.append([no,r[1],r[2],r[3],r[4],body]); row+=1; n+=len(body)
            muse_md.append(f'## No.{no}｜{r[2]}\n\n（カテゴリ：{r[1]}／{r[3]}）\n\n{body}\n')
        total+=n
        ix=cur_index.get(no)
        ws1.append([no,(ix[1] if ix else rows[0][1]),(ix[2] if ix else rows[0][2]),f'{start}〜{row-1}',n,(ix[5] if ix and len(ix)>5 else '') or '','Muse'])
for ws in (ws1,ws2):
    for c in ws[1]: c.font=hdr; c.fill=fill
    ws.freeze_panes='A2'
for r in ws2.iter_rows(min_row=2):
    for c in r: c.font=base; c.alignment=Alignment(vertical='top',wrap_text=(c.column==6))
for r in ws1.iter_rows(min_row=2):
    for c in r: c.font=base
for col,w in zip('ABCDEF',[6,18,40,40,8,120]): ws2.column_dimensions[col].width=w
for col,w in zip('ABCDEFG',[6,18,50,14,10,70,10]): ws1.column_dimensions[col].width=w
maxno=max(groups)
lines=[
 'トレーナー経営大学｜ナレッジ全文（正本・Museと共用）',
 f'最終更新：{today}　いちばん大きいNo.：{maxno}',
 '',
 'このスプレッドシートが、ゆうきさんの事業ナレッジの正本です（2026-12-14、ゆうきさんの決定）。',
 '【ゆうきナレッジ】このスプレッドシートは「ゆうきナレッジ」です。中野美香さんのナレッジ（小顔など）は別の枠「中野美香ナレッジ」フォルダに入れ、ここには入れません（2026-12-15、ゆうきさん）。',
 '役割：Museはナレッジ・情報を出す係（ここに書き足す）。Claude Codeは、それを読んでAIエージェントを作ったり、大きな作業をしたりする係。',
 '人が読むときは目次スプレッドシートからGoogleドキュメントを開く方が読みやすいです。',
 '',
 '【タブの使い方】',
 '・資料一覧：資料ごとに、No.・全文タブの何行目に入っているか・入れた人（Claude／Muse）を書いています。',
 '・全文：1行＝1つの章・節。F列が本文です。長い節は分割して複数行に入れています（E列に 1/2 のように表示）。',
 '・タブは「使い方」「資料一覧」「全文」の3つだけです（2026-12-17に重複タブを削除済み。再生成で復活させないでください）。',
 '',
 '【書き足し方（Museへ）】',
 '・新しいナレッジは、「全文」と「資料一覧」の最後に、今のいちばん大きいNo.＋1で書き足してください。空いている行を作らないでください。',
 '・「入れた人」がClaudeの行は書き換えないでください。Claudeが作り直すときに上書きされます。直したいときは、新しいNo.で「〇〇の訂正」として足してください（No.が大きい方を優先します）。',
 '・Museの行は、Claudeが作り直しても消えずにそのまま残ります。',
 '・体についての言い方：受講生がすることは「経絡を地図にした筋肉・筋膜へのアプローチ」「整える・緩める」と書き、「指圧」「治る」「治療」「診断」とは書きません。直す必要があるときは、Claudeが直して作り直します。',
 '・お客様・受講生の名前や個人が分かる情報は入れないでください（仮名にする）。',
 '',
 '【Claudeが読むとき】',
 '・作業を始めるたびに「資料一覧」のいちばん大きいNo.を確かめ、前に読んだNo.より大きい分だけ読みます（記録はClaudeの側に残します）。',
 '・Claudeの資料を更新したときは、このシートを作り直します（Museの行は残す。リンクは同じまま）。',
 '・「（Claudeの見立て）」「判断待ち」と書かれた部分は、確定した方針ではありません。',
 '・技術教材（プログラムA 1-1-1〜1-1-12、プログラムB 2-1-1）は、原本PDFの本文も入っています。原本には誤りがあるため、正しい表現は「原本の誤り・修正済み表現一覧」を優先してください。',
 f'・資料数：{ndocs}（うちMuseの追加分：{len({num(r[0]) for r in muse_rows})}）　本文の文字数：約{total:,}文字',
]
for l in lines: ws0.append([l])
ws0['A1'].font=Font(name='Arial',bold=True,size=14)
for r in ws0.iter_rows(min_row=2):
    for c in r: c.font=base
ws0.column_dimensions['A'].width=120
wb.save(out_xlsx)
os.makedirs(REPO+'/deliverables',exist_ok=True)
open(REPO+'/deliverables/sheet_muse_rows.md','w',encoding='utf-8').write(
 '# ナレッジ全文スプレッドシート｜Museの追加分（写し）\n\n> 正本はナレッジ全文スプレッドシート。ここは、ナレッジボックスで探せるように写したもの。No.が大きい方が新しい。\n\n'+'\n'.join(muse_md))
print(json.dumps({'docs':ndocs,'rows':row-1,'chars':total,'max_no':maxno,'muse_nos':sorted({num(r[0]) for r in muse_rows}),
 'new_claude':new_claude,'gone':gone,'fixed_muse_nos':sorted(set(fixlog))},ensure_ascii=False))
