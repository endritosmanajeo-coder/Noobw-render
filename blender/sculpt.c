// sculpt.c - 23 Dec 2026: turns a skeleton of soft shapes into one skin (signed distance field). Built by sculpt.py.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define ST 32
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
// prim: 0 type(0 cone,1 egg) 1 k 2 op(0 add,1 cut) 3 bone | 4-6 a | 7-9 b | 10 ra 11 rb 12 waist | 13-15 u 16 f | 17-25 R | 26-28 r | 29 bound radius (from the middle) | 30 mat
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline float prim(const float*q,const float*p){
  if(q[0]<.5f){ float ba[3]={q[7]-q[4],q[8]-q[5],q[9]-q[6]},pa[3]={p[0]-q[4],p[1]-q[5],p[2]-q[6]}; float f=q[16]; const float*u=q+13; float g=1.f;
    if(f<.999f||f>1.001f){ float s=dot(pa,u)*(1.f/f-1.f); pa[0]+=u[0]*s; pa[1]+=u[1]*s; pa[2]+=u[2]*s; }
    float bb=dot(ba,ba)+1e-9f,t=dot(pa,ba)/bb; t=t<0?0:(t>1?1:t); float n[3]={pa[0]-ba[0]*t,pa[1]-ba[1]*t,pa[2]-ba[2]*t}; float l=sqrtf(dot(n,n))+1e-9f; float r=(q[10]+(q[11]-q[10])*t)*(1.f-q[12]*4.f*t*(1.f-t));
    if(f<.999f||f>1.001f){ float nu=dot(n,u)/l,s=nu*(1.f/f-1.f); float m[3]={n[0]/l+u[0]*s,n[1]/l+u[1]*s,n[2]/l+u[2]*s}; g=sqrtf(dot(m,m)); }
    return (l-r)/g; }
  float d[3]={p[0]-q[4],p[1]-q[5],p[2]-q[6]}; const float*R=q+17,*r=q+26; float x=dot(d,R)/r[0],y=dot(d,R+3)/r[1],z=dot(d,R+6)/r[2]; float k0=sqrtf(x*x+y*y+z*z); float X=x/r[0],Y=y/r[1],Z=z/r[2]; float k1=sqrtf(X*X+Y*Y+Z*Z);
  if(k0<1e-4f) return -MIN(r[0],MIN(r[1],r[2])); float d1=k0*(k0-1.f)/k1; return d1; }
static inline float smin(float a,float b,float k){ if(k<=1e-5f) return MIN(a,b); float h=k-fabsf(a-b); if(h<0) h=0; h/=k; return MIN(a,b)-h*h*k*.25f; }
static float field(const float*P,const int*id,int n,const float*p){ float d=1e9f; for(int i=0;i<n;i++){ const float*q=P+id[i]*ST; float e=prim(q,p); d=q[2]<.5f?smin(d,e,q[1]):-smin(-d,e,q[1]); } return d; }
static float mid[3];
// grid: nx*ny*nz values, x fastest last (C order [x][y][z])
void grid(const float*P,int n,const float*o,float h,int nx,int ny,int nz,float*G){
  const int B=8; int bx=(nx+B-1)/B,by=(ny+B-1)/B,bz=(nz+B-1)/B; float half=h*(B-1)*.5f,rad=half*1.7320508f+h;
  #pragma omp parallel
  { int*id=malloc(sizeof(int)*n); float*dc=malloc(sizeof(float)*n);
    #pragma omp for schedule(dynamic,4)
    for(int I=0;I<bx;I++) for(int J=0;J<by;J++) for(int K=0;K<bz;K++){
      float c[3]={o[0]+h*(I*B)+half,o[1]+h*(J*B)+half,o[2]+h*(K*B)+half}; float best=1e9f;
      for(int i=0;i<n;i++){ const float*q=P+i*ST; float m[3]={(q[4]+q[7])*.5f-c[0],(q[5]+q[8])*.5f-c[1],(q[6]+q[9])*.5f-c[2]}; float far=sqrtf(dot(m,m))-q[29]; dc[i]=far; if(q[2]<.5f&&far<best+rad*2+12.f){ float e=prim(q,c); if(e<best) best=e; } }
      int i1=MIN(I*B+B,nx),j1=MIN(J*B+B,ny),k1=MIN(K*B+B,nz);
      if(best>rad+9.f){ for(int i=I*B;i<i1;i++)for(int j=J*B;j<j1;j++)for(int k=K*B;k<k1;k++) G[((size_t)i*ny+j)*nz+k]=best; continue; }
      int m=0; for(int i=0;i<n;i++) if(dc[i]<MAX(best,0)+2*rad+P[i*ST+1]+1.f) id[m++]=i;
      for(int i=I*B;i<i1;i++)for(int j=J*B;j<j1;j++)for(int k=K*B;k<k1;k++){ float p[3]={o[0]+h*i,o[1]+h*j,o[2]+h*k}; G[((size_t)i*ny+j)*nz+k]=field(P,id,m,p); }
    } free(id); free(dc); } }
// ---------------------------------------------------------------- noise
static inline unsigned hs(int x,int y,int z){ unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline float gr(int x,int y,int z,float a,float b,float c){ unsigned h=hs(x,y,z)&15; float u=h<8?a:b,v=h<4?b:(h==12||h==14?a:c); return ((h&1)?-u:u)+((h&2)?-v:v); }
static float ns(float x,float y,float z){ int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z); float a=x-X,b=y-Y,c=z-Z; float u=a*a*a*(a*(a*6-15)+10),v=b*b*b*(b*(b*6-15)+10),w=c*c*c*(c*(c*6-15)+10);
  #define L(t,p,q) ((p)+(t)*((q)-(p)))
  return L(w,L(v,L(u,gr(X,Y,Z,a,b,c),gr(X+1,Y,Z,a-1,b,c)),L(u,gr(X,Y+1,Z,a,b-1,c),gr(X+1,Y+1,Z,a-1,b-1,c))),L(v,L(u,gr(X,Y,Z+1,a,b,c-1),gr(X+1,Y,Z+1,a-1,b,c-1)),L(u,gr(X,Y+1,Z+1,a,b-1,c-1),gr(X+1,Y+1,Z+1,a-1,b-1,c-1)))); }
static float fbm(const float*p,float f,int o){ float s=0,a=1,t=0; for(int i=0;i<o;i++){ s+=a*ns(p[0]*f+i*17.3f,p[1]*f-i*9.1f,p[2]*f+i*5.7f); t+=a; a*=.5f; f*=2.03f; } return s/t; }
// skin details per point: V n*3, N n*3 (normals). out: W n*4 bones, WT n*4 weights, A n*8 : 0 fibre 1 wrinkle 2 vein 3 hollow(ao) 4 near a joint 5 mat 6 large noise 7 fine noise ; D n*3 direction of the nearest bone
void info(const float*P,int np,int nb,const float*V,const float*N,int n,float soft,const float*fq,int*W,float*WT,float*A,float*Dr){
  #pragma omp parallel
  { float*bd=malloc(sizeof(float)*nb); int*id=malloc(sizeof(int)*np);
    #pragma omp for schedule(dynamic,512)
    for(int v=0;v<n;v++){ const float*p=V+v*3,*N0=N+v*3; for(int b=0;b<nb;b++) bd[b]=1e9f; float best=1e9f; int m=0; float dir[3]={0,0,0},sw=0,jt=0,mt=0,bm=1e9f;
      for(int i=0;i<np;i++){ const float*q=P+i*ST; float c[3]={(q[4]+q[7])*.5f-p[0],(q[5]+q[8])*.5f-p[1],(q[6]+q[9])*.5f-p[2]}; float far=sqrtf(dot(c,c))-q[29]; if(far>14.f) continue; id[m++]=i; if(q[2]>.5f) continue; float e=prim(q,p); int b=(int)q[3]; if(b>=0&&e<bd[b]) bd[b]=e; if(e<best) best=e; if(e<bm){bm=e; mt=q[30];} }
      for(int j=0;j<m;j++){ const float*q=P+id[j]*ST; if(q[0]>.5f||q[2]>.5f) continue; float e=prim(q,p)-best; if(e>2.5f) continue; float ba[3]={q[7]-q[4],q[8]-q[5],q[9]-q[6]}; float l=sqrtf(dot(ba,ba))+1e-6f; if(l<.4f) continue; float w=expf(-e*2.2f)*MIN(l,6.f); float s=dot(ba,dir)<0?-1.f:1.f; for(int k=0;k<3;k++) dir[k]+=s*ba[k]/l*w; sw+=w; float pa[3]={p[0]-q[4],p[1]-q[5],p[2]-q[6]}; float t=dot(pa,ba)/(l*l)*l; float ed=MIN(t,l-t); jt+=w*expf(-ed*ed/(6.f)); }
      float dl=sqrtf(dot(dir,dir)); if(dl<1e-5f){dir[0]=0;dir[1]=0;dir[2]=1;dl=1;} for(int k=0;k<3;k++) dir[k]/=dl; float dn=dot(dir,N0); for(int k=0;k<3;k++) dir[k]-=dn*N0[k]; dl=sqrtf(dot(dir,dir))+1e-6f; for(int k=0;k<3;k++) dir[k]/=dl; float cr[3]={N0[1]*dir[2]-N0[2]*dir[1],N0[2]*dir[0]-N0[0]*dir[2],N0[0]*dir[1]-N0[1]*dir[0]};
      for(int k=0;k<3;k++) Dr[v*3+k]=dir[k];
      // four best bones
      int wi[4]={-1,-1,-1,-1}; float wd[4]={1e9f,1e9f,1e9f,1e9f}; for(int b=0;b<nb;b++) if(bd[b]<wd[3]){ int k=3; while(k>0&&bd[b]<wd[k-1]){wd[k]=wd[k-1];wi[k]=wi[k-1];k--;} wd[k]=bd[b]; wi[k]=b; }
      float s=0; for(int k=0;k<4;k++){ float w=wi[k]<0?0:expf(-(wd[k]-wd[0])/soft); if(w<.01f) w=0; WT[v*4+k]=w; W[v*4+k]=wi[k]<0?0:wi[k]; s+=w; } for(int k=0;k<4;k++) WT[v*4+k]/=s;
      float f1=0,f2=0,t1=0; for(int q=-7;q<=7;q++){ float g=expf(-q*q*.035f); float a[3],b[3]; for(int k=0;k<3;k++){ a[k]=p[k]+dir[k]*q*fq[3]; b[k]=p[k]+cr[k]*q*fq[3]*.8f; } f1+=g*(ns(a[0]*fq[0],a[1]*fq[0],a[2]*fq[0])+.55f*ns(a[0]*fq[0]*2.1f+9,a[1]*fq[0]*2.1f,a[2]*fq[0]*2.1f)); f2+=g*(ns(b[0]*fq[1]+31,b[1]*fq[1],b[2]*fq[1])+.5f*ns(b[0]*fq[1]*2.2f,b[1]*fq[1]*2.2f+7,b[2]*fq[1]*2.2f)); t1+=g; }
      float wp[3]={p[0]+2.2f*fbm(p,.16f,2),p[1]+2.2f*ns(p[1]*.16f+40,p[2]*.16f,p[0]*.16f),p[2]+2.2f*ns(p[2]*.16f-20,p[0]*.16f,p[1]*.16f)}; float r1=1-fabsf(ns(wp[0]*fq[2],wp[1]*fq[2],wp[2]*fq[2]))*2.2f,r2=1-fabsf(ns(wp[0]*fq[2]*2.1f+5,wp[1]*fq[2]*2.1f,wp[2]*fq[2]*2.1f))*2.2f; float vn=MAX(powf(MAX(r1,0),9.f),.6f*powf(MAX(r2,0),9.f)); float big=ns(p[0]*.05f+3,p[1]*.05f,p[2]*.05f); vn*=MAX(0.f,MIN(1.f,.5f+3.f*big));
      float ao=0; for(int q=1;q<=3;q++){ float h=q*1.25f; float x[3]={p[0]+N0[0]*h,p[1]+N0[1]*h,p[2]+N0[2]*h}; float d=field(P,id,m,x); ao+=MAX(0.f,(h-d)/h)*(q==1?.45f:q==2?.33f:.22f); }
      A[v*8]=f1/t1; A[v*8+1]=f2/t1; A[v*8+2]=vn; A[v*8+3]=MIN(1.f,ao); A[v*8+4]=sw>0?jt/sw:0; A[v*8+5]=mt; A[v*8+6]=fbm(p,.07f,3); A[v*8+7]=fbm(p,.9f,3); }
    free(bd); free(id); } }
// ---------------------------------------------------------------- noise for any points
void nz(const float*V,int n,float f,int oct,float*out){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++) out[i]=fbm(V+i*3,f,oct); }
void ridge(const float*V,int n,float f,float warp,float*out){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++){ const float*p=V+i*3; float w[3]={p[0]+warp*ns(p[0]*f*.6f,p[1]*f*.6f,p[2]*f*.6f),p[1]+warp*ns(p[1]*f*.6f+40,p[2]*f*.6f,p[0]*f*.6f),p[2]+warp*ns(p[2]*f*.6f-20,p[0]*f*.6f,p[1]*f*.6f)}; float a=1-fabsf(ns(w[0]*f,w[1]*f,w[2]*f))*2.2f,b=1-fabsf(ns(w[0]*f*2.1f+5,w[1]*f*2.1f,w[2]*f*2.1f))*2.2f; out[i]=MAX(powf(MAX(a,0),9.f),.6f*powf(MAX(b,0),9.f)); } }
// noise that is smeared along the directions D (lines on skin)
void lic(const float*V,const float*D,int n,float f,float step,int L,float*out){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++){ float s=0,t=0; for(int q=-L;q<=L;q++){ float g=expf(-2.2f*q*q/(float)(L*L)); float p[3]; for(int k=0;k<3;k++) p[k]=V[i*3+k]+D[i*3+k]*q*step; s+=g*(ns(p[0]*f,p[1]*f,p[2]*f)+.55f*ns(p[0]*f*2.1f+9,p[1]*f*2.1f,p[2]*f*2.1f)); t+=g; } out[i]=s/t; } }
