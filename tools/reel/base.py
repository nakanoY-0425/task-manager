import sys,json,subprocess,math,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from PIL import Image
cfg=json.load(open(sys.argv[1])); idx=[int(x) for x in sys.argv[2].split(',')]
W,H=1080,1920; cv2.setNumThreads(1); FPS=30
def png(k): return np.array(Image.open(k+'.png').convert('RGBA')).astype(np.float32)/255
A={k:png(k) for k in('sweat','bulb','rays','star','q','pika','kira')}
def put(im,a,cx,cy,sx,sy=None,rot=0,op=1):
    sy=sx if sy is None else sy
    if sx<=.01 or sy<=.01 or op<=0: return
    h,w=a.shape[:2]; c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    M=np.array([[c*sx,-s*sy,0],[s*sx,c*sy,0]],np.float32); R=int(math.hypot(w*sx,h*sy)/2)+3
    M[0,2]=R-(M[0,0]*w/2+M[0,1]*h/2); M[1,2]=R-(M[1,0]*w/2+M[1,1]*h/2)
    pre=a.copy(); pre[...,:3]*=pre[...,3:]; p=cv2.warpAffine(pre,M,(2*R,2*R),flags=cv2.INTER_AREA if sx<1 else cv2.INTER_LINEAR)
    x0,y0=int(round(cx-R)),int(round(cy-R)); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
    if X1<=X0 or Y1<=Y0: return
    q=p[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=q[...,3:]*op; roi=im[Y0:Y1,X0:X1].astype(np.float32)
    im[Y0:Y1,X0:X1]=np.clip(roi*(1-al)+q[...,2::-1]*255*op,0,255).astype(np.uint8)
def pop(u,m=1.2,d=.3):
    if u<0: return 0
    if u<d*.5: return m*math.sin(u/(d*.5)*math.pi/2)
    if u<d: return m+(1-m)*(u-d*.5)/(d*.5)
    return 1
def marks(im,t,k):
    for m in cfg['marks']:
        a,b=m['in'],m['out']
        if not(a<=t<b): continue
        u=(t-a)*k; e=(b-t)*k; f=min(1,e/.12)
        if m['type']=='sweat':
            for i,(x,y,s,d) in enumerate(((880,640,.52,0),(960,560,.38,.28),(925,790,.34,.55))):
                v=u-d
                if v<0: continue
                g=min(1,v/.45); yy=y-60*(1-g)**2+ (10*math.sin((v-.45)*4) if v>.45 else 0); st=1+.22*math.sin(math.pi*g)
                put(im,A['sweat'],x,yy,s*pop(v,1.15)/math.sqrt(st),s*pop(v,1.15)*st,rot=6,op=f)
        if m['type']=='q': put(im,A['q'],150,700,.72*pop(u,1.35),rot=9*math.sin(u*9)*max(.25,1-u),op=f)
        if m['type']=='bulb':
            x,y=880,m.get('y',345); s=.6*pop(u,1.25)
            on=u>.42 or (.12<u<.2) or (.28<u<.34)
            if u>.42:
                pl=1+.07*math.sin((u-.42)*7); put(im,A['rays'],x,y-9,.62*pop(u-.42,1.2)*pl,op=f)
            put(im,A['bulb'] if on else A['bulb']*np.array([.55,.55,.6,1],np.float32),x,y,s,op=f)
            if u>.42: put(im,A['pika'],m.get('tx',640),m.get('ty',y-30),.68*pop(u-.42,1.3),op=f)
        if m['type']=='star':
            for i,(x,y,s,d) in enumerate(((130,560,.62,0),(945,610,.72,.08),(1000,790,.36,.2),(75,760,.34,.16))):
                v=u-d
                if v<0: continue
                put(im,A['star'],x,y,s*pop(v,1.3)*(1+.16*math.sin(v*8)),rot=60*(1-min(1,v/.4)),op=f)
            put(im,A['kira'],230,m.get('ty',440),.62*pop(u-.1,1.3),op=f)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='../seg/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
def masks(f):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)))
    return [np.squeeze(x.numpy_view()).astype(np.float32).copy() for x in r.confidence_masks]
w,h=W//4,H//4
for j in idx:
    s=cfg['segs'][j]; n=round(s['dur']*FPS)
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(s['src']),'-i',cfg['video'],'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    F=[]; 
    while len(F)<n:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        F.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
    while len(F)<n: F.append(F[-1])
    MS=[masks(f) for f in F]; top=[];chin=[];fx=[]
    for m in MS:
        hy=np.where((m[1]>.5).sum(1)>3)[0]; ys,xs=np.where(m[3]>.5); top.append(hy.min()/m[1].shape[0]*H); chin.append(np.percentile(ys,99.5)/m[1].shape[0]*H); fx.append(np.median(xs)/m[1].shape[1]*W)
    cc=s.get('chin',cfg['chin']); ch=np.median(chin); x=np.median(fx); z=max(cfg['scale']*s.get('zoom',1),(H-cc)/(H-ch)+.003)
    dy=cc-ch*z; dx=np.clip(540-x*z,W-W*z,0)
    print(j,'top %d chin %d..%d x %d'%(np.median(top)*z+dy,min(chin)*z+dy,max(chin)*z+dy,x*z+dx),'bottom %d'%(H*z+dy),flush=True)
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f"{cfg['out']}_{j:02d}.mp4"],stdin=subprocess.PIPE)
    prev=None
    for i,f in enumerate(F):
        m=np.clip((cv2.resize(1-MS[i][0],(W//2,H//2))-.35)/.3,0,1); prev=m if prev is None else .6*m+.4*prev
        a=cv2.resize(cv2.GaussianBlur(prev,(0,0),2.5),(W,H))[...,None]
        sm=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32); k=np.clip(1-cv2.dilate(cv2.resize(prev,(w,h)),np.ones((9,9))),0,1)
        nu=cv2.GaussianBlur(sm*k[...,None],(0,0),5.5); de=cv2.GaussianBlur(k,(0,0),5.5)[...,None]
        s8=cv2.resize(sm*k[...,None],(w//4,h//4)); k8=cv2.resize(k,(w//4,h//4)); nu2=cv2.resize(cv2.GaussianBlur(s8,(0,0),10),(w,h)); de2=cv2.resize(cv2.GaussianBlur(k8,(0,0),10),(w,h))[...,None]
        t=np.clip(de*4,0,1); bg=nu/(de+1e-4)*t+nu2/(de2+1e-4)*(1-t); bg=np.clip(cv2.resize(bg,(W,H))*1.10+14,0,255)
        o=(f*a+bg*(1-a)).astype(np.uint8)
        o=cv2.warpAffine(o,np.float32([[z,0,dx],[0,z,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        marks(o,s['at']+i/FPS,cfg.get('rate',1)); q.stdin.write(o.tobytes())
    q.stdin.close(); q.wait()
