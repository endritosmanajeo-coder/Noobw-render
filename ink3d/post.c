#include <stdint.h>
void finish(const uint8_t*a,const uint8_t*b,const uint16_t*v,const int8_t*g,int gs,const uint8_t*lut,uint8_t*o,int n,int w,int bl,int sat){
 int h=n/w; for(int y=0;y<h;y++){ const uint8_t*A=a+4l*y*w,*B=b+3l*y*w; const uint16_t*V=v+(long)y*w; const int8_t*N=g+(long)y*gs; uint8_t*O=o+3l*y*w; int16_t R[2048],Gg[2048],Bb[2048];
  for(int x=0;x<w;x++){ int r=A[4*x],q=A[4*x+1],c=A[4*x+2]; int br=B[3*x]*bl>>8,bg=B[3*x+1]*bl>>8,bb=B[3*x+2]*bl>>8; r=r+((255-r)*br>>8); q=q+((255-q)*bg>>8); c=c+((255-c)*bb>>8); int l=(r*77+q*150+c*29)>>8; r=l+((r-l)*sat>>8); q=l+((q-l)*sat>>8); c=l+((c-l)*sat>>8); int k=V[x],m=N[x]; r=(r*k>>8)+m; q=(q*k>>8)+m; c=(c*k>>8)+m; R[x]=r<0?0:r>255?255:r; Gg[x]=q<0?0:q>255?255:q; Bb[x]=c<0?0:c>255?255:c; }
  for(int x=0;x<w;x++){ O[3*x]=lut[R[x]]; O[3*x+1]=lut[256+Gg[x]]; O[3*x+2]=lut[512+Bb[x]]; } } }
