import json
B=[0,1.815,2.508,3.569,4.831,6.154,9.046,10.892,14.569,17.523,19.496,21.558,23.081,24.7333]
Z=[1.16,1,1,1,1.08,1,1.08,1,1,1,1,1,1]
segs=[]
for a,b,z in zip(B,B[1:],Z):
    f0,f1=round(a*30),round(b*30); segs.append(dict(src=round(f0/30,4),at=f0/30,dur=(f1-f0)/30,zoom=z))
json.dump(dict(video='../r3v1/ret.mp4',out='b3',scale=1.16,chin=1105,rate=1,segs=segs,marks=[dict(type='sweat',**{'in':6.2,'out':9.0}),dict(type='q',**{'in':7.0,'out':9.0}),dict(type='bulb',**{'in':12.15,'out':14.55}),dict(type='star',**{'in':19.55,'out':21.5})]),open('c3.json','w'))
b=[[0,[]] for _ in range(4)]
for i in sorted(range(len(segs)),key=lambda i:-segs[i]['dur']):
    k=min(b,key=lambda x:x[0]); k[0]+=segs[i]['dur']; k[1].append(i)
print('\n'.join(','.join(map(str,sorted(k[1]))) for k in b))
