// longhair.c - 23 Dec 2026: physics and growing of long wet hair (the giant's mane, ropes made of hair). Built and called by longhair.py.
//   sim()    a bunch of strands: heavy, not stretchy, a little stiff, sticky when wet, wind, moving balls / eggs / capsules / boxes / distance grids, ground
//   grow()   tens of thousands of single hairs around the guide strands: they lie in wet strings, the strings lie in locks
//   rope()   the single hairs of a twisted rope;  tubes() the cheap far version of a rope;  deep() how deep points stick in the colliders
// All loops give the same result on any number of threads.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
typedef unsigned int uint;
static inline float dot(const float*a,const float*b){ return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
static inline void cross(const float*a,const float*b,float*c){ c[0]=a[1]*b[2]-a[2]*b[1]; c[1]=a[2]*b[0]-a[0]*b[2]; c[2]=a[0]*b[1]-a[1]*b[0]; }
static inline float unit(float*a){ float l=sqrtf(dot(a,a)); float k=1.f/(l+1e-12f); a[0]*=k; a[1]*=k; a[2]*=k; return l; }
static inline float clampf(float x,float a,float b){ return x<a?a:(x>b?b:x); }
static inline float smo(float a,float b,float x){ float t=clampf((x-a)/(b-a+1e-9f),0,1); return t*t*(3-2*t); }
// ---------------------------------------------------------------- small smooth random numbers
static inline uint h32(uint x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16; return x; }
static inline float rnd(uint a){ return (h32(a)&0xffffff)*(1.f/16777216.f); }
static inline float n1(uint sd,float x){ float f=floorf(x); int i=(int)f; float t=x-f; uint k=sd*7919u; float a=rnd(k+(uint)i)*2-1,b=rnd(k+(uint)i+1u)*2-1; float u=t*t*t*(t*(t*6-15)+10); return a+(b-a)*u; }
// ---------------------------------------------------------------- colliders
#define CS 40
// row: 0 type (0 egg, 1 capsule along z, 2 box, 3 distance grid) 1 friction 2 extra distance (world) 3 wet stick 0..1 | 4-7 egg: half sizes; capsule: radius at -z, radius at +z, half length; box: half sizes, round edge; grid: its number
//      8-19 matrix at the start of the picture (3 rows of 4), 20-31 at the end | 32 bound radius around the local origin (local units) | 33 who feels it: 0 all, 1 normal locks, 2 strands on the face
typedef struct { int type,grid,who; float mu,mar,stick,bound,s,q[4]; float A[9],t[3],I[9],A0[9],t0[3]; } Col;
static void setcol(Col*c,const float*r,float a0,float a1){
  c->type=(int)r[0]; c->mu=r[1]; c->mar=r[2]; c->stick=r[3]; for(int k=0;k<4;k++) c->q[k]=r[4+k]; c->grid=(int)r[4]; c->bound=r[32]; c->who=(int)r[33];
  const float*M0=r+8,*M1=r+20; for(int i=0;i<3;i++){ for(int j=0;j<3;j++){ c->A0[i*3+j]=M0[i*4+j]+(M1[i*4+j]-M0[i*4+j])*a0; c->A[i*3+j]=M0[i*4+j]+(M1[i*4+j]-M0[i*4+j])*a1; } c->t0[i]=M0[i*4+3]+(M1[i*4+3]-M0[i*4+3])*a0; c->t[i]=M0[i*4+3]+(M1[i*4+3]-M0[i*4+3])*a1; }
  const float*a=c->A; float d=a[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*a[7]-a[4]*a[6]); float k=1.f/d; float*I=c->I; c->s=cbrtf(fabsf(d));
  I[0]=(a[4]*a[8]-a[5]*a[7])*k; I[1]=(a[2]*a[7]-a[1]*a[8])*k; I[2]=(a[1]*a[5]-a[2]*a[4])*k; I[3]=(a[5]*a[6]-a[3]*a[8])*k; I[4]=(a[0]*a[8]-a[2]*a[6])*k; I[5]=(a[2]*a[3]-a[0]*a[5])*k; I[6]=(a[3]*a[7]-a[4]*a[6])*k; I[7]=(a[1]*a[6]-a[0]*a[7])*k; I[8]=(a[0]*a[4]-a[1]*a[3])*k; }
static inline void loc(const Col*c,const float*x,float*q){ float d[3]={x[0]-c->t[0],x[1]-c->t[1],x[2]-c->t[2]}; q[0]=dot(c->I,d); q[1]=dot(c->I+3,d); q[2]=dot(c->I+6,d); }
// distance in local units and its direction g; S grids, GI (offset,nx,ny,nz), GF (origin, cell)
static inline float dist(const Col*c,const float*q,float*g,const float*S,const int*GI,const float*GF){
  if(c->type==0){ float x=q[0]/c->q[0],y=q[1]/c->q[1],z=q[2]/c->q[2]; float k0=sqrtf(x*x+y*y+z*z)+1e-9f; g[0]=x/c->q[0]; g[1]=y/c->q[1]; g[2]=z/c->q[2]; float k1=unit(g)+1e-9f; return k0*(k0-1.f)/k1; }
  if(c->type==1){ float L=c->q[2],z=clampf(q[2],-L,L); g[0]=q[0]; g[1]=q[1]; g[2]=q[2]-z; float l=unit(g); return l-(c->q[0]+(c->q[1]-c->q[0])*(z+L)/(2*L+1e-9f)); }
  if(c->type==2){ float a[3]; int m=0; for(int k=0;k<3;k++){ a[k]=fabsf(q[k])-(c->q[k]-c->q[3]); if(a[k]>a[m]) m=k; }
    if(a[m]<=0){ g[0]=g[1]=g[2]=0; g[m]=q[m]<0?-1.f:1.f; return a[m]-c->q[3]; }
    for(int k=0;k<3;k++) g[k]=a[k]>0?(q[k]<0?-a[k]:a[k]):0; float l=unit(g); return l-c->q[3]; }
  const int*I=GI+c->grid*4; const float*F=GF+c->grid*4; float h=1.f/F[3],x=(q[0]-F[0])*h,y=(q[1]-F[1])*h,z=(q[2]-F[2])*h; int nx=I[1],ny=I[2],nz=I[3];
  if(x<0||y<0||z<0||x>=nx-1||y>=ny-1||z>=nz-1){ g[0]=g[1]=0; g[2]=1; return 1e3f; }
  int i=(int)x,j=(int)y,k=(int)z; float a=x-i,b=y-j,c_=z-k; const float*s=S+I[0]+((size_t)i*ny+j)*nz+k; size_t dx=(size_t)ny*nz,dy=nz;
  float v000=s[0],v001=s[1],v010=s[dy],v011=s[dy+1],v100=s[dx],v101=s[dx+1],v110=s[dx+dy],v111=s[dx+dy+1];
  float c00=v000+(v001-v000)*c_,c01=v010+(v011-v010)*c_,c10=v100+(v101-v100)*c_,c11=v110+(v111-v110)*c_; float c0=c00+(c01-c00)*b,c1=c10+(c11-c10)*b;
  g[0]=c1-c0; g[1]=(c01-c00)*(1-a)+(c11-c10)*a; g[2]=((v001-v000)*(1-b)+(v011-v010)*b)*(1-a)+((v101-v100)*(1-b)+(v111-v110)*b)*a; unit(g); return c0+(c1-c0)*a; }
// half width of the gap in the hair in front of the face at height z (head units): w = eyes, mouth, below the chin
static inline float curtain(const float*w,float z){ if(z>3.2f) return 0; if(z>.2f) return w[0]*(3.2f-z)/3.f; if(z>-4.2f) return w[0]+(w[1]-w[0])*smo(-1.6f,-4.2f,z); return w[1]+(w[2]-w[1])*smo(-7.5f,-12.f,z); }
static inline void toworld(const Col*c,const float*g,float*n){ n[0]=dot(c->A,g); n[1]=dot(c->A+3,g); n[2]=dot(c->A+6,g); unit(n); }
// ---------------------------------------------------------------- physics
typedef struct { int ns,np,sub,it,npin,ncol,nlink,head,style; float dt,t,g[3],drag,bend,damp,comp,ground,mug,katt,krep,vis,wind[3],gust,turb,sc,partk,facey,stickd,vmax,grip; } Par;
#define NP 256
static void stretch(int n,float*x,const float*w,const float*L,const float*al,float*lam){
  float nv[NP][3],b[NP],u[NP],r[NP]; int m=n-1;
  for(int i=0;i<m;i++){ for(int k=0;k<3;k++) nv[i][k]=x[(i+1)*3+k]-x[i*3+k]; float l=unit(nv[i]); r[i]=-(l-L[i])-al[i]*lam[i]; b[i]=w[i]+w[i+1]+al[i]+1e-7f; }
  for(int i=0;i<m-1;i++) u[i]=-w[i+1]*dot(nv[i],nv[i+1]);
  for(int i=1;i<m;i++){ float f=u[i-1]/b[i-1]; b[i]-=f*u[i-1]; r[i]-=f*r[i-1]; if(b[i]<1e-7f) b[i]=1e-7f; }
  r[m-1]/=b[m-1]; for(int i=m-2;i>=0;i--) r[i]=(r[i]-u[i]*r[i+1])/b[i];
  for(int i=0;i<n;i++){ if(w[i]==0) continue; for(int k=0;k<3;k++){ float d=0; if(i<m) d-=nv[i][k]*r[i]; if(i>0) d+=nv[i-1][k]*r[i-1]; x[i*3+k]+=w[i]*d; } }
  for(int i=0;i<m;i++) lam[i]+=r[i]; }
// the neighbour strand y next to point x: e = way to it, square to my own direction T (a neighbour never pulls me up or down, it may hang longer than I do)
static inline int beside(const float*y,const float*L,int np,int i,const float*x,const float*T,float*e,float*at){
  float j=(float)i; for(int r=0;r<2;r++){ int a=(int)j; if(a>np-2) a=np-2; if(a<0) a=0; float t=j-a; const float*p=y+a*3; for(int k=0;k<3;k++) e[k]=p[k]+(p[3+k]-p[k])*t-x[k]; float al=dot(e,T); if(r==1){ for(int k=0;k<3;k++) e[k]-=T[k]*al; break; } j-=al/(L[a]+1e-6f); if(j<0||j>np-1) return 0; }
  *at=j; return 1; }
// X,V points and speeds (ns*np*3); L length of each piece; W 1/weight (0 = held); AL give of each piece; pins PI: number, PA -> PB: place at the start and the end; C colliders; LK neighbours (ns*nlink, -1 = none), LD (ns*nlink*3): nearest, farthest distance, pull; MG distance to colliders per point; SG (ns*8): side -1/+1, the three widths of the gap in front of the face for this strand on its own side and on the other side (head units), 1 = a strand that lies on the face; GT,GW style: place in head space per point and how strongly it is held there (1/s, 0 = free)
void sim(const Par*p,float*X,float*V,const float*L,const float*W,const float*AL,const int*PI,const float*PA,const float*PB,const float*C,const float*S,const int*GI,const float*GF,const int*LK,const float*LD,const float*MG,const float*SG,const float*GT,const float*GW){
  int ns=p->ns,np=p->np,n=ns*np,K=p->nlink; float h=p->dt/p->sub,ih=1.f/h; float*Q=malloc(sizeof(float)*n*3),*Y=malloc(sizeof(float)*n*3),*U=malloc(sizeof(float)*n*3),*CN=malloc(sizeof(float)*n*7); Col*c=malloc(sizeof(Col)*(p->ncol+1));
  #pragma omp parallel for schedule(static)
  for(int k=0;k<n;k++){ const float*x=X+k*3; float t=p->t; float a=.6f*sinf(x[0]*.021f+x[1]*.017f-t*1.31f)+.4f*sinf(x[0]*.043f-x[2]*.031f+t*2.17f+1.7f)+.25f*sinf(x[1]*.071f+x[2]*.053f-t*3.9f); float f=1+p->gust*a; float q=p->turb; int g=k/np; float ph=rnd(g*31u+7u)*6.28f;
    U[k*3]=p->wind[0]*f+q*(sinf(x[1]*.09f+x[2]*.05f+t*1.9f)+.5f*sinf(ph+t*3.3f)); U[k*3+1]=p->wind[1]*f+q*(sinf(x[0]*.08f-x[2]*.06f+t*1.6f+2.f)+.5f*sinf(ph*1.7f+t*2.9f)); U[k*3+2]=p->wind[2]*f; }
  for(int s=0;s<p->sub;s++){ float a0=(float)s/p->sub,a1=(float)(s+1)/p->sub; for(int j=0;j<p->ncol;j++) setcol(c+j,C+j*CS,a0,a1);
    float kd=p->drag*h,fd=1.f/(1.f+kd);
    #pragma omp parallel for schedule(static)
    for(int k=0;k<n;k++){ float*x=X+k*3,*v=V+k*3; for(int a=0;a<3;a++){ Q[k*3+a]=x[a]; if(W[k]>0){ v[a]=(v[a]+h*p->g[a]+kd*U[k*3+a])*fd; x[a]+=h*v[a]; } } }
    for(int j=0;j<p->npin;j++){ int k=PI[j]; for(int a=0;a<3;a++) X[k*3+a]=PA[j*3+a]+(PB[j*3+a]-PA[j*3+a])*a1; }
    if(p->style){ const Col*o=c+p->head;
      #pragma omp parallel for schedule(static)
      for(int k=0;k<n;k++) if(GW[k]>0&&W[k]>0){ const float*g=GT+k*3; float f=1-expf(-GW[k]*h); for(int a=0;a<3;a++) X[k*3+a]+=(dot(o->A+a*3,g)+o->t[a]-X[k*3+a])*f; } }
    if(K>0){ memcpy(Y,X,sizeof(float)*n*3); float ka=1-expf(-p->katt*h),kr=1-expf(-p->krep*h);
      #pragma omp parallel for schedule(static)
      for(int g=0;g<ns;g++) for(int i=2;i<np;i++){ int k=g*np+i; if(W[k]==0) continue; float d[3]={0,0,0},T[3]; int m=0; const float*x=Y+k*3; for(int q=0;q<3;q++) T[q]=Y[(i<np-1?k+1:k)*3+q]-Y[(k-1)*3+q]; unit(T);
        for(int a=0;a<K;a++){ int o=LK[g*K+a]; if(o<0) continue; float e[3],al_; const float*ld=LD+(g*K+a)*3; if(!beside(Y+o*np*3,L+o*np,np,i,x,T,e,&al_)) continue; float l=sqrtf(dot(e,e))+1e-6f,f=0; if(l>ld[1]) f=(l-ld[1])/l*ka*ld[2]; else if(l<ld[0]) f=(l-ld[0])/l*kr; if(f==0) continue; m++; for(int q=0;q<3;q++) d[q]+=e[q]*f*.5f; }
        if(m) for(int q=0;q<3;q++) X[k*3+q]+=d[q]/(float)(m>2?m*.5f:1.f); } }
    float kb=MIN(.9f,p->bend*h*60.f),ih2=ih*ih,ks=1-expf(-h*30.f);
    #pragma omp parallel for schedule(static)
    for(int g=0;g<ns;g++){ float*x=X+g*np*3,*q0=Q+g*np*3,*cn=CN+g*np*7; const float*w=W+g*np,*l=L+g*np,*al=AL+g*np; float lam[NP],a2[NP]; for(int i=0;i<np;i++){ lam[i]=0; a2[i]=al[i]*ih2; cn[i*7]=0; }
      const float*sg=SG+g*8; int me=sg[7]>.5f?2:1;
      for(int it=0;it<p->it;it++){
        for(int i=1;i<np-1;i++){ float la=l[i-1],lb=l[i],f=1.f/(la+lb); float b[3]; for(int k=0;k<3;k++) b[k]=x[i*3+k]-(x[(i-1)*3+k]*lb+x[(i+1)*3+k]*la)*f; for(int k=0;k<3;k++){ if(w[i]>0) x[i*3+k]-=kb*.5f*b[k]; if(w[i-1]>0) x[(i-1)*3+k]+=kb*.5f*b[k]*lb*f; if(w[i+1]>0) x[(i+1)*3+k]+=kb*.5f*b[k]*la*f; } }
        stretch(np,x,w,l,a2,lam);
        float arc=0;
        for(int i=1;i<np;i++){ arc+=l[i-1]; if(w[i]==0) continue; float*P=x+i*3; float mg=MG[g*np+i];
          for(int j=0;j<p->ncol;j++){ const Col*o=c+j; if(o->who&&o->who!=me) continue; float q[3],gr[3],nn[3]; loc(o,P,q); if(dot(q,q)>o->bound*o->bound) continue;
            if(j==p->head&&p->partk>0&&sg[1]>0&&q[1]<p->facey&&q[2]<3.2f){ float sd=q[0]*sg[0]<-.2f?-sg[0]:sg[0]; float wz=curtain(sd==sg[0]?sg+1:sg+4,q[2]),sx=q[0]*sd; float dy=smo(p->facey,p->facey-1.2f,q[1]); if(sx<wz){ float m=(wz-sx)*(1-expf(-p->partk*h))*dy; m=MIN(m,.02f); for(int k=0;k<3;k++) P[k]+=o->A[k*3]*sd*m; loc(o,P,q); } }
            float d=dist(o,q,gr,S,GI,GF)*o->s-mg-o->mar; float lim=o->stick>0&&arc<p->stickd&&q[2]>.4f?.09f*p->sc:0; if(d>=lim) continue; toworld(o,gr,nn); float pc[3]={dot(o->A0,q)+o->t0[0],dot(o->A0+3,q)+o->t0[1],dot(o->A0+6,q)+o->t0[2]}; // where this spot of the collider was before
            if(d>=0){ float f=d*o->stick*ks; for(int k=0;k<3;k++) P[k]-=nn[k]*f; continue; }
            float dep=MIN(-d,.45f*p->sc+2.f*h*60.f); float mv[3]; for(int k=0;k<3;k++){ mv[k]=(P[k]-pc[k])-(q0[i*3+k]-pc[k]); }
            float vc[3]={(P[0]-pc[0]),(P[1]-pc[1]),(P[2]-pc[2])}; for(int k=0;k<3;k++) mv[k]=(P[k]-q0[i*3+k])-vc[k]; // move against the collider
            float mn=dot(mv,nn); float tg[3]={mv[0]-nn[0]*mn,mv[1]-nn[1]*mn,mv[2]-nn[2]*mn}; float tl=sqrtf(dot(tg,tg))+1e-9f; float f=MIN(1.f,o->mu*dep/tl+o->mu*h*p->grip); for(int k=0;k<3;k++) P[k]+=nn[k]*dep-tg[k]*f;
            cn[i*7]=1; for(int k=0;k<3;k++){ cn[i*7+1+k]=nn[k]; cn[i*7+4+k]=vc[k]*ih; } }
          float zg=p->ground+mg*.25f; if(P[2]<zg){ float dep=zg-P[2]; P[2]=zg; float mv[2]={P[0]-q0[i*3],P[1]-q0[i*3+1]}; float tl=sqrtf(mv[0]*mv[0]+mv[1]*mv[1])+1e-9f,f=MIN(1.f,p->mug*(MIN(dep,2.f*h*h*60.f)+h*h*60.f)/tl); P[0]-=mv[0]*f; P[1]-=mv[1]*f; cn[i*7]=1; cn[i*7+1]=cn[i*7+2]=0; cn[i*7+3]=1; cn[i*7+4]=cn[i*7+5]=cn[i*7+6]=0; } } }
      float*v=V+g*np*3; for(int i=0;i<np;i++){ float*u=v+i*3; for(int k=0;k<3;k++) u[k]=(x[i*3+k]-q0[i*3+k])*ih; if(cn[i*7]>0){ const float*nn=cn+i*7+1,*vc=cn+i*7+4; float r[3]={u[0]-vc[0],u[1]-vc[1],u[2]-vc[2]}; float vn=dot(r,nn); if(vn>0) for(int k=0;k<3;k++) u[k]-=nn[k]*vn; } float sp=sqrtf(dot(u,u)); if(sp>p->vmax){ float f=p->vmax/sp; for(int k=0;k<3;k++) u[k]*=f; } }
      float cd=MIN(.45f,p->damp*h*24.f); if(cd>0){ float pr[3]={v[0],v[1],v[2]}; for(int i=1;i<np-1;i++){ float cu[3]; for(int k=0;k<3;k++){ cu[k]=v[i*3+k]; if(w[i]>0) v[i*3+k]+=cd*(.5f*(pr[k]+v[(i+1)*3+k])-cu[k]); pr[k]=cu[k]; } } } }
    if(K>0&&p->vis>0){ memcpy(Y,V,sizeof(float)*n*3); float kv=1-expf(-p->vis*h);
      #pragma omp parallel for schedule(static)
      for(int g=0;g<ns;g++) for(int i=2;i<np;i++){ int k=g*np+i; if(W[k]==0) continue; float d[3]={0,0,0}; int m=0; for(int a=0;a<K;a++){ int o=LK[g*K+a]; if(o<0) continue; const float*y=Y+(o*np+i)*3; for(int q=0;q<3;q++) d[q]+=y[q]; m++; } if(m) for(int q=0;q<3;q++) V[k*3+q]+=kv*(d[q]/m-Y[k*3+q]); } } }
  free(Q); free(Y); free(U); free(CN); free(c); }
// ---------------------------------------------------------------- how deep are points in the colliders? D gets the smallest distance per point (world units, < 0 = inside), at the END matrices
void deep(int n,const float*P,int nc,const float*C,const float*S,const int*GI,const float*GF,float*D){ Col*c=malloc(sizeof(Col)*(nc+1)); for(int j=0;j<nc;j++) setcol(c+j,C+j*CS,1,1);
  #pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++){ float b=1e9f; for(int j=0;j<nc;j++){ float q[3],g[3]; loc(c+j,P+i*3,q); if(dot(q,q)>c[j].bound*c[j].bound) continue; float d=dist(c+j,q,g,S,GI,GF)*c[j].s; if(d<b) b=d; } D[i]=b; } free(c); }
// ---------------------------------------------------------------- frames along a strand that do not spin (T,N,B per point)
static void frames(int np,const float*x,const float*n0,float*F){ float pn[3]={n0[0],n0[1],n0[2]};
  for(int i=0;i<np;i++){ float*T=F+i*9,*N=T+3,*B=T+6; int a=MAX(0,i-1),b=MIN(np-1,i+1); for(int k=0;k<3;k++) T[k]=x[b*3+k]-x[a*3+k]; unit(T); float d=dot(pn,T); for(int k=0;k<3;k++) N[k]=pn[k]-T[k]*d; if(unit(N)<1e-4f){ float e[3]={fabsf(T[0])<.8f?1.f:0.f,fabsf(T[0])<.8f?0.f:1.f,0}; cross(T,e,N); unit(N); } cross(T,N,B); memcpy(pn,N,12); } }
static inline void crom(const float*x,int np,float f,float*o,float*tg){ int i=(int)f; if(i>np-2) i=np-2; if(i<0) i=0; float t=f-i; const float*a=x+MAX(0,i-1)*3,*b=x+i*3,*c=x+(i+1)*3,*d=x+MIN(np-1,i+2)*3; float t2=t*t,t3=t2*t; for(int k=0;k<3;k++){ float m0=(c[k]-a[k])*(i>0?.5f:1.f),m1=(d[k]-b[k])*(i<np-2?.5f:1.f); o[k]=(2*t3-3*t2+1)*b[k]+(t3-2*t2+t)*m0+(3*t2-2*t3)*c[k]+(t3-t2)*m1; if(tg) tg[k]=(6*t2-6*t)*(b[k]-c[k])+(3*t2-4*t+1)*m0+(3*t2-2*t)*m1; } }
// ---------------------------------------------------------------- the single hairs
#define KS 28
// row: 0-2 guides 3,4 weight of the 2nd and 3rd at the root | 5-7 root seen from the mixed guide root, in the frame of guide 0 | 8,9 place of the string in the lock (disc) | 10,11 place of the hair in the string (disc) | 12 length 0..1 | 13 loose 0..1 | 14 number of the string 15 number of the hair | 16 thickness | 17 string radius 18 lock radius | 19 how much this string melts into the lock 0..1 | 20 kind (0 hair, 1 core) | 21 height over the skin | 22 waves of the string | 23 twist | 24 waves of the whole lock 25 its number
typedef struct { int ng,np,nc,m,ncol; float sc,rad,rootlen,cam[3],px,len,smooth; } GP;
void grow(const GP*p,const float*G,const float*N0,const float*K,const float*tt,const float*C,const float*S,const int*GI,const float*GF,float*P,float*R){
  int ng=p->ng,np=p->np,m=p->m; float sc=p->sc; float*F=malloc(sizeof(float)*ng*np*9); Col*c=malloc(sizeof(Col)*(p->ncol+1)); for(int j=0;j<p->ncol;j++) setcol(c+j,C+j*CS,1,1);
  #pragma omp parallel for schedule(static)
  for(int g=0;g<ng;g++) frames(np,G+g*np*3,N0+g*3,F+g*np*9);
  #pragma omp parallel for schedule(static,64)
  for(int i=0;i<p->nc;i++){ const float*k=K+i*KS; int g[3]={(int)k[0],(int)k[1],(int)k[2]}; float lf=k[12],loose=k[13]; uint ss=(uint)k[14],sh=(uint)k[15]*3u+100003u; int core=k[20]>.5f; float rs=k[17]*sc,rl=k[18]*sc;
    for(int j=0;j<m;j++){ float u=tt[j]*lf,f=u*(np-1),s=u*p->len; // s = way along the hair in head units
      float cl=smo(.0f,.17f,u),w1=k[3]*(1-cl),w2=k[4]*(1-cl); float x[3]; crom(G+g[0]*np*3,np,f,x,0); if(w1+w2>1e-4f){ float y[3],z[3]; crom(G+g[1]*np*3,np,f,y,0); crom(G+g[2]*np*3,np,f,z,0); float w0=1-w1-w2; for(int q=0;q<3;q++) x[q]=x[q]*w0+y[q]*w1+z[q]*w2; }
      int a=MIN((int)f,np-2); float t=f-a; const float*Fa=F+(g[0]*np+a)*9,*Fb=Fa+9; float N[3],B[3]; for(int q=0;q<3;q++){ N[q]=Fa[3+q]+(Fb[3+q]-Fa[3+q])*t; B[q]=Fa[6+q]+(Fb[6+q]-Fa[6+q])*t; }
      float fr=expf(-s/p->rootlen)*(1-smo(p->rootlen*2.2f,p->rootlen*4.5f,s)),in=1-fr; // near the root every hair still sits at its own place
      float L=rl*in*(1-k[19]*smo(.18f,.75f,u)),en=smo(.6f,6.f,s); float wv=k[22]*sc*en; float on=L*k[8]+wv*(n1(ss,s*.21f)+.45f*n1(ss+77u,s*.55f)),ob=L*k[9]+wv*(n1(ss+31u,s*.21f+5.f)+.45f*n1(ss+91u,s*.55f+3.f));
      float bead=1+.30f*n1(ss+13u,s*.62f)+.18f*n1(ss+17u,s*1.9f); float tip=1-.80f*smo(.62f,1.f,u); float r=rs*bead*tip*in; float ph=k[23]*s+n1(ss+5u,s*.17f)*1.6f,cp=cosf(ph),sp=sinf(ph); float hx=k[10]*cp-k[11]*sp,hy=k[10]*sp+k[11]*cp;
      if(!core){ hx+=.30f*n1(sh,s*.5f); hy+=.30f*n1(sh+1u,s*.5f+7.f); } on+=r*hx; ob+=r*hy;
      if(loose>0){ float e=loose*sc*smo(.3f,7.f,s); on+=e*(n1(sh+2u,s*.16f)+.35f*n1(sh+3u,s*.55f)); ob+=e*(n1(sh+4u,s*.16f+3.f)+.35f*n1(sh+6u,s*.55f+9.f)); }
      if(k[24]>0){ uint sl=(uint)k[25]+7000u; float e=k[24]*sc*smo(1.f,9.f,s); on+=e*(n1(sl,s*.105f)+.4f*n1(sl+1u,s*.27f)); ob+=e*(n1(sl+2u,s*.105f+4.f)+.4f*n1(sl+3u,s*.27f+8.f)); }
      for(int q=0;q<3;q++) x[q]+=N[q]*on+B[q]*ob+(Fa[q]*k[5]+Fa[3+q]*k[6]+Fa[6+q]*k[7])*sc*fr;
      float rad=p->rad*sc*k[16]*(core?tip*bead:(1-.72f*smo(.70f,1.f,tt[j]))); if(core) rad=MAX(rad*in,.15f*rad);
      if(p->px>0){ float d[3]={x[0]-p->cam[0],x[1]-p->cam[1],x[2]-p->cam[2]}; float mn=p->px*sqrtf(dot(d,d))*(1-.6f*smo(.85f,1.f,tt[j])); rad=MAX(rad,mn); }
      if(j>0) for(int o=0;o<p->ncol;o++) for(int it=0;it<3;it++){ float q[3],gr[3],nn[3]; loc(c+o,x,q); if(dot(q,q)>c[o].bound*c[o].bound) break; float d=dist(c+o,q,gr,S,GI,GF)*c[o].s-k[21]*sc*MIN(1.f,s*2.5f)-(o==0?0:rad); if(d>=0) break; toworld(c+o,gr,nn); d=MAX(d,-1.2f*sc); for(int q_=0;q_<3;q_++) x[q_]-=nn[q_]*d; }
      float*o=P+((size_t)i*m+j)*3; o[0]=x[0]; o[1]=x[1]; o[2]=x[2]; R[(size_t)i*m+j]=rad; } }
  free(F); free(c); }
