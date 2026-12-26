import json
D=24.7333; W,G="#FFFFFF","#FFE066"; Y=1255; L=[]
def T(n,a,b,s,size,c,x,y,w=12,kf=None):
    L.append(dict(id='L%d'%len(L),name=n,**{'in':a},out=b,object=dict(type='text',x=x,y=y,runs=[dict(text=s,size=size,fill=dict(color=c))]),effects=[dict(type='stroke',width=w)],transform=dict(scale=[100,100],anchor=[x,y-30],position=[x,y-30],opacity=100),keyframes=kf or {}))
def R(n,a,b,x,y,w,h,c,op,kf=None):
    p=[x+w/2,y+h/2]; L.append(dict(id='L%d'%len(L),name=n,**{'in':a},out=b,object=dict(type='rect',x=x,y=y,w=w,h=h,fill=dict(color=c)),transform=dict(scale=[100,100],anchor=p,position=p,opacity=op),keyframes=kf or {}))
pop=lambda a,m=108:{'transform.scale':[dict(t=a,v=[0,0],ease='easeOut'),dict(t=a+.11,v=[m,m],ease='easeInOut'),dict(t=a+.17,v=[100,100])]}
fade=lambda a:{'transform.opacity':[dict(t=a,v=0),dict(t=a+.12,v=100)]}
T('題名1',0,2.508,'ノウハウを集めるほど動けない',72,W,540,292,14)
T('題名2',0,2.508,'正解さがしが原因です',96,'#FFE45C',540,415,18)
T('CTA1',21.558,D,'コメントで「ロードマップ」',60,'#FFE45C',540,300,10); T('CTA2',21.558,D,'ロードマップ配布中',52,W,540,374,10); R('CTA箱',21.558,D,60,232,960,170,'#000000',62)
# 図：声の「行動・検証・改善」に合わせて順に出す
a=12.14
T('図1',a,14.569,'行動',84,W,210,1530,12,pop(a)); T('図→1',a+.36,14.569,'→',60,W,365,1524,12,fade(a+.36)); T('図2',a+.36,14.569,'検証',84,W,520,1530,12,pop(a+.36)); T('図→2',a+.74,14.569,'→',60,W,675,1524,12,fade(a+.74)); T('図3',a+.74,14.569,'改善',84,G,830,1530,12,pop(a+.74,115))
def seg(a,b,parts):
    m=sum(p[1] for p in parts); t=a; o=[]
    for p in parts: d=(b-a)*p[1]/m; o.append((t,t+d)+tuple([p[0]]+list(p[2:]))); t+=d
    return o
C=[]
C+=seg(0,1.815,[('集客のノウハウを',11,100,W),('集めるほど',6,110,W),('動けなくなって',8,112,W)])
C+=[(1.815,2.508,'これが落とし穴なんです',82,W,1)]
C+=[(2.508,3.569,'正解だけ\n求めてしまうんです',100,W),(3.569,4.831,'でも、行動していないから',76,W)]
C+=seg(4.831,6.154,[('検証も改善も',9,108,W),('回せない',4,118,W)])
C+=seg(6.154,7.892,[('結局、\n何が正解なのか',14,100,W),('わからないまま',7,110,W)])
C+=[(7.892,8.55,'また次のノウハウを',97,W),(8.55,9.046,'探しに行く',110,W)]
C+=[(9.046,10.0,'地上戦のノウハウは',97,W),(10.0,10.892,'企画の答えじゃないんです',76,W,1)]
C+=[(10.892,12.10,'行動できる状態にして',88,W),(12.10,13.15,'行動・検証・改善を',97,W),(13.15,13.90,'回すこと自体が',110,W),(13.90,14.569,'ノウハウなんです',108,G)]
C+=[(14.569,16.138,'そして、僕は\nこの記録を',104,W),(16.138,17.523,'AIに学習させて\n回しています',100,W),(17.523,18.523,'うまくいったことも',97,W),(18.523,19.046,'失敗したことも',108,W),(19.046,19.496,'積んでいく',116,W)]
C+=seg(19.496,21.558,[('次に誰がやっても',9,104,W),('再現できる形に',11,112,G),('残していくんです',9,104,W)])
C+=seg(21.558,23.081,[('今週の行動を',9,110,W),('一緒に決めていきましょう',13,76,W)])
C+=[(23.081,23.48,'コメント欄に',110,W),(23.48,24.1,'「ロードマップ」と',100,G),(24.1,D,'書いてください',108,W)]
for c in C:
    a,b,s,z,col=c[:5]
    if a==0: T('字幕',a,b,s,z,col,520,Y)
    else: T('字幕',a,b,s,z,col,520,Y,12,pop(a))
    if len(c)>5: w=len(s)*z+60; R('帯',a,b,520-w/2,Y-z*1.02,w,z*1.42,'#3FB4F5',100,{'transform.scale':[dict(t=a,v=[0,100],ease='easeOut'),dict(t=a+.14,v=[100,100])]})
    print('%.2f-%.2f'%(a,b),s.replace('\n','/'))
json.dump(dict(doc=dict(comps=[dict(layers=L)])),open('req3.json','w'),ensure_ascii=False)
