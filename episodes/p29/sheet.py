import cv2,numpy as np,sys
P,a,b,n,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; T=[]
for f in np.linspace(a,b,n).astype(int):
    i=cv2.resize(cv2.imread(f'{P}/g_{f:04d}.jpg'),(234,416),interpolation=cv2.INTER_AREA); cv2.putText(i,str(f),(4,16),0,.5,(0,255,255),1); T.append(i)
c=8
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,86])
