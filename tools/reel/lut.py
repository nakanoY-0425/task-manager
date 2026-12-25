import cv2,numpy as np,sys
N=33; a,b=cv2.VideoCapture('b2.mp4'),cv2.VideoCapture('g2.mp4'); S=np.zeros((N,N,N,3)); C=np.zeros((N,N,N)); X=[];Y=[]
for k in range(10,740,30):
    a.set(1,k); b.set(1,k); x=a.read()[1]; y=b.read()[1]
    x=cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(float); y=cv2.resize(y,(540,960),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(float); X.append(x[::7]);Y.append(y[::7])
X=np.concatenate(X)/255;Y=np.concatenate(Y)
def F(x): r,g,b=x.T; return np.stack([np.ones_like(r),r,g,b,r*r,g*g,b*b,r*g,g*b,r*b,r**3,g**3,b**3,r*r*g,r*r*b,g*g*r,g*g*b,b*b*r,b*b*g,r*g*b],1)
w,*_=np.linalg.lstsq(F(X),Y,rcond=None); print('poly err',np.abs(F(X)@w-Y).mean(0),np.percentile(np.abs(F(X)@w-Y),99))
G=np.stack(np.meshgrid(*[np.linspace(0,1,N)]*3,indexing='ij'),-1).reshape(-1,3); np.save('lut.npy',np.clip(F(G)@w,0,255).reshape(N,N,N,3).astype(np.float32))
print('white',F(np.array([[1,1,1.]]))@w,'black',F(np.array([[0,0,0.]]))@w,'yellow',F(np.array([[.3,.88,1.]]))@w)
