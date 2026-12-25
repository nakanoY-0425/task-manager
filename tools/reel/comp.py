# comp.py doc.json base.mp4 capdir lut.npy out.mp4 [a,b start,end sec]
import sys,json,subprocess,numpy as np,cv2
from PIL import Image
cv2.setNumThreads(1)
docf,base,capd,lutf,out,t0,t1=sys.argv[1:8]; t0,t1=float(t0),float(t1); W,H=1080,1920
d=json.load(open(docf)); d=d.get('data',d); L=[l for l in d['doc']['comps'][0]['layers'] if l.get('object',{}).get('type') in('text','rect')]
lut=np.load(lutf); N=lut.shape[0]
g=np.arange(256)*(N-1)/255; 
def grade(im):
    q=im.astype(np.float32)*(N-1)/255; i=np.minimum(q.astype(np.int32),N-2); f=q-i
    o=np.zeros(im.shape,np.float32)
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
                o+=lut[i[...,0]+a,i[...,1]+b,i[...,2]+c]*w[...,None]
    return o
def kf(ks,t):
    if t<=ks[0]['t']: return ks[0]['v']
    for p,q in zip(ks,ks[1:]):
        if t<q['t']:
            u=(t-p['t'])/(q['t']-p['t']); e=p.get('ease')
            u=1-(1-u)**2 if e=='easeOut' else (u*u*(3-2*u) if e else u)
            v0,v1=p['v'],q['v']; return [a+(b-a)*u for a,b in zip(v0,v1)] if isinstance(v0,list) else v0+(v1-v0)*u
    return ks[-1]['v']
P={}
for l in L:
    if l['object']['type']=='text':
        a=np.array(Image.open(f"{capd}/{l['id']}.png")).astype(np.float32)/255; a[...,:3]=a[...,2::-1]*a[...,3:]
        ys,xs=np.where(a[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; P[l['id']]=(a[y0:y1,x0:x1],x0,y0)
    else:
        o=l['object']; w,h=int(o['w']),int(o['h']); c=o['fill']['color']; bgr=[int(c[i:i+2],16)/255 for i in(5,3,1)]
        a=np.ones((h,w,4),np.float32); a[...,:3]=bgr; P[l['id']]=(a,o['x'],o['y'])
def draw(im,l,t):
    a,x0,y0=P[l['id']]; T=l['transform']; K=l.get('keyframes',{})
    s=kf(K['transform.scale'],t) if 'transform.scale' in K else T['scale']; op=(kf(K['transform.opacity'],t) if 'transform.opacity' in K else T['opacity'])/100
    p=kf(K['transform.position'],t) if 'transform.position' in K else T['position']; an=T['anchor']; sx,sy=s[0]/100,s[1]/100
    if sx<.01 or sy<.01 or op<=0: return
    X0=(x0-an[0])*sx+p[0]; Y0=(y0-an[1])*sy+p[1]
    if abs(sx-1)>1e-3 or abs(sy-1)>1e-3: a=cv2.resize(a,(max(1,round(a.shape[1]*sx)),max(1,round(a.shape[0]*sy))),interpolation=cv2.INTER_AREA if sx<1 else cv2.INTER_LINEAR)
    X0,Y0=round(X0),round(Y0); ax,ay=max(0,-X0),max(0,-Y0); X1,Y1=min(W,X0+a.shape[1]),min(H,Y0+a.shape[0]); 
    if X1<=max(0,X0) or Y1<=max(0,Y0): return
    r=im[max(0,Y0):Y1,max(0,X0):X1]; q=a[ay:ay+r.shape[0],ax:ax+r.shape[1]]*op; r*=1-q[...,3:]; r+=q[...,:3]*255
n0,n1=round(t0*30),round(t1*30)
i=subprocess.Popen(['ffmpeg','-v','error','-ss',str(n0/30),'-i',base,'-frames:v',str(n1-n0),'-vf','lut3d=g.cube:interp=tetrahedral','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for k in range(n0,n1):
    b=i.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32); t=k/30+1e-4
    for l in reversed(L):
        if l['in']<=t<l['out']: draw(im,l,t)
    o.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
o.stdin.close(); o.wait()
