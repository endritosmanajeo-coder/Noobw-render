// air.c - 23 Dec 2026: real air, added AFTER the render: a sea of clouds, street fog, lamp glow, lightning, rain, and Blender's colours. Built and called by air.py.
//   Every function works on 16 rays at once (AVX-512, with a plain C version for other machines). All light is linear, all lengths are world units.
//   noise_make -> the 3D noise volumes (once) | light_make -> how much moon, sky and town light reaches every place in the clouds (once per picture)
//   march -> the air in front of every small pixel | join -> puts it over the big picture | rain | lut_make / lut_use -> AgX
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define FN static inline __attribute__((always_inline))
#define FAR_ 9e4f
// ================================================================= 16 numbers at once
#if defined(__AVX512F__) && defined(__AVX512BW__) && defined(__AVX512DQ__) && !defined(PLAIN)
#include <immintrin.h>
typedef __m512 F; typedef __m512i I; typedef __mmask16 M;
FN F K(float x){return _mm512_set1_ps(x);}            FN I KI(int x){return _mm512_set1_epi32(x);}
FN F vmin(F a,F b){return _mm512_min_ps(a,b);}        FN F vmax(F a,F b){return _mm512_max_ps(a,b);}
FN F vabs(F a){return _mm512_abs_ps(a);}              FN F vrsq(F a){return _mm512_rsqrt14_ps(a);}
FN F vflo(F a){return _mm512_floor_ps(a);}            FN I vint(F a){return _mm512_cvttps_epi32(a);}
FN F vflt(I a){return _mm512_cvtepi32_ps(a);}         FN F sel(M m,F a,F b){return _mm512_mask_blend_ps(m,b,a);}
FN M lt(F a,F b){return _mm512_cmp_ps_mask(a,b,_CMP_LT_OQ);}  FN M le(F a,F b){return _mm512_cmp_ps_mask(a,b,_CMP_LE_OQ);}
FN int any(M m){return m!=0;}                         FN M mand(M a,M b){return a&b;}   FN M mnot(M a){return (M)~a;}   FN M mor(M a,M b){return a|b;}
FN I gat(const uint32_t*p,I i){return _mm512_i32gather_epi32(i,p,4);}
FN F tabf(const float*t,I i){return _mm512_permutexvar_ps(i,_mm512_loadu_ps(t));}   FN I tabi(const int*t,I i){return _mm512_permutexvar_epi32(i,_mm512_loadu_si512(t));}
FN I ishl(I a,I s){return _mm512_sllv_epi32(a,s);}    FN I ishr(I a,int s){return _mm512_srli_epi32(a,s);}  FN I ishc(I a,int s){return _mm512_slli_epi32(a,s);}
FN I iand(I a,I b){return _mm512_and_si512(a,b);}     FN I ior(I a,I b){return _mm512_or_si512(a,b);}   FN I iadd(I a,I b){return _mm512_add_epi32(a,b);} FN I isub(I a,I b){return _mm512_sub_epi32(a,b);}
FN I imin(I a,I b){return _mm512_min_epi32(a,b);}     FN I imax(I a,I b){return _mm512_max_epi32(a,b);} FN I imul(I a,I b){return _mm512_mullo_epi32(a,b);}
FN I madd(I a,I b){return _mm512_madd_epi16(a,b);}    FN I mulhi(I a,I b){return _mm512_mulhi_epu16(a,b);} FN I add16(I a,I b){return _mm512_add_epi16(a,b);}
FN F ld(const float*p){return _mm512_loadu_ps(p);}    FN void st(float*p,F a){_mm512_storeu_ps(p,a);}
FN float hsum(F a){return _mm512_reduce_add_ps(a);}   FN float hmax(F a){return _mm512_reduce_max_ps(a);} FN float hmin(F a){return _mm512_reduce_min_ps(a);}
FN F pow2i(F p,F n){return _mm512_scalef_ps(p,n);}
FN F vlog2(F x){ F e=_mm512_getexp_ps(x),m=_mm512_getmant_ps(x,_MM_MANT_NORM_1_2,_MM_MANT_SIGN_zero); return e+(((K(-.081614484f)*m+K(.64514237f))*m-K(2.1206751f))*m+K(4.0700908f))*m-K(2.5128546f); }
#else
typedef float F __attribute__((vector_size(64))); typedef int32_t I __attribute__((vector_size(64))); typedef I M;
#define EACH for(int k=0;k<16;k++)
FN F K(float x){F r; EACH r[k]=x; return r;}          FN I KI(int x){I r; EACH r[k]=x; return r;}
FN F sel(M m,F a,F b){return (F)(((I)a&m)|((I)b&~m));}
FN F vmin(F a,F b){return sel(a<b,a,b);}              FN F vmax(F a,F b){return sel(a<b,b,a);}
FN F vabs(F a){return (F)((I)a&KI(0x7fffffff));}      FN F vrsq(F a){F r; EACH r[k]=1.f/sqrtf(a[k]); return r;}
FN F vflo(F a){F r; EACH r[k]=floorf(a[k]); return r;} FN I vint(F a){return __builtin_convertvector(a,I);} FN F vflt(I a){return __builtin_convertvector(a,F);}
FN M lt(F a,F b){return a<b;}  FN M le(F a,F b){return a<=b;}  FN int any(M m){int r=0; EACH r|=m[k]; return r!=0;} FN M mand(M a,M b){return a&b;} FN M mnot(M a){return ~a;} FN M mor(M a,M b){return a|b;}
FN I gat(const uint32_t*p,I i){I r; EACH r[k]=(int)p[i[k]]; return r;}
FN F tabf(const float*t,I i){F r; EACH r[k]=t[i[k]&15]; return r;} FN I tabi(const int*t,I i){I r; EACH r[k]=t[i[k]&15]; return r;}
FN I ishl(I a,I s){return a<<s;} FN I ishr(I a,int s){typedef uint32_t U __attribute__((vector_size(64))); return (I)((U)a>>s);} FN I ishc(I a,int s){return a<<s;}
FN I iand(I a,I b){return a&b;} FN I ior(I a,I b){return a|b;} FN I iadd(I a,I b){return a+b;} FN I isub(I a,I b){return a-b;} FN I imul(I a,I b){return a*b;}
FN I imin(I a,I b){M m=a<b; return (a&m)|(b&~m);} FN I imax(I a,I b){M m=a<b; return (b&m)|(a&~m);}
typedef int16_t S16 __attribute__((vector_size(64))); typedef uint16_t U16 __attribute__((vector_size(64)));
FN I madd(I a,I b){I r; S16 x=(S16)a,y=(S16)b; EACH r[k]=(int)x[2*k]*y[2*k]+(int)x[2*k+1]*y[2*k+1]; return r;}
FN I mulhi(I a,I b){U16 x=(U16)a,y=(U16)b,r; for(int k=0;k<32;k++) r[k]=(uint16_t)(((uint32_t)x[k]*y[k])>>16); return (I)r;} FN I add16(I a,I b){return (I)((U16)a+(U16)b);}
FN F ld(const float*p){F r; memcpy(&r,p,64); return r;} FN void st(float*p,F a){memcpy(p,&a,64);}
FN float hsum(F a){float r=0; EACH r+=a[k]; return r;} FN float hmax(F a){float r=a[0]; EACH r=a[k]>r?a[k]:r; return r;} FN float hmin(F a){float r=a[0]; EACH r=a[k]<r?a[k]:r; return r;}
FN F pow2i(F p,F n){return (F)((I)p+(vint(n)<<23));}
FN F vlog2(F x){ I b=(I)x; F e=vflt(((b>>23)&KI(255))-KI(127)),m=(F)((b&KI(0x7fffff))|KI(0x3f800000)); return e+(((K(-.081614484f)*m+K(.64514237f))*m-K(2.1206751f))*m+K(4.0700908f))*m-K(2.5128546f); }
#endif
FN F clamp(F x,float a,float b){return vmin(vmax(x,K(a)),K(b));}   FN F sat(F x){return clamp(x,0,1);}   FN F mix(F a,F b,F t){return a+(b-a)*t;}
FN F smooth(F x){x=sat(x); return x*x*(K(3)-K(2)*x);}               FN F vsqrt(F a){a=vmax(a,K(1e-20f)); return a*vrsq(a);}
FN F vexp(F x){ x=vmax(x,K(-80.f))*K(1.44269504f); F n=vflo(x),f=x-n; return pow2i(K(1)+f*(K(.69314718f)+f*(K(.24022651f)+f*(K(.05550411f)+f*(K(.00961813f)+f*K(.00133336f))))),n); }
FN F vatan(F x){ F a=vabs(x); M b=lt(K(1),a); F z=sel(b,K(1)/vmax(a,K(1e-9f)),a),s=z*z; F r=z*(K(.99997726f)+s*(K(-.33262347f)+s*(K(.19354346f)+s*(K(-.11643287f)+s*(K(.05265332f)+s*K(-.01172120f)))))); r=sel(b,K(1.5707963f)-r,r); return sel(lt(x,K(0)),-r,r); }
FN F vsin(F x){ x=x*K(.15915494f); x=x-vflo(x+K(.5f)); F y=K(16)*x*(K(.5f)-vabs(x)); return y*(K(.775f)+K(.225f)*vabs(y)); }   FN F vcos(F x){return vsin(x+K(1.5707963f));}
static inline float satf(float x){return x<0?0:x>1?1:x;}  static inline float minf(float a,float b){return a<b?a:b;}  static inline float maxf(float a,float b){return a>b?a:b;}
// ================================================================= settings (air.py reads this list from the text: only float)
typedef struct {
  float o[3], R[9], f, cx, cy;               // camera: place | right, up, forward | focal length and middle of the picture in pixels
  float T, turn, step;                       // seconds | turns the jitter | 2 = the air is made at half size
  float z0, z1, cover, density, hills, puff, wisp, soft, size, towers, wind[3], boil, reach;
  float moon[3], moonc[3], gfwd, gback, wback, glow, deep, inner, crisp;      // direction to the moon, its light, how strongly the clouds shine around the moon
  float sky[3], under[3], town[3], townx, towny, townr;                    // light from above | light of the town from below and where it is
  float haze[3], hazed, hazeh, hazeg;                            // far haze above the clouds: colour, thickness per unit, height, glow towards the moon
  float flash, flashp[3], flashc[3], flashr, flashsee, flashsil, flashdark; // lightning: 0..1, place, colour, size of the glow, how deep we look into the cloud, how black silhouettes are
  float fog, fogh, fogz, fogc[3], fogn, fogs, fogw[3], fogr;     // street fog: thickness, height, ground, own light, noise strength and size, wind, reach
  float lampg, lampr0, lampk;                                    // lamps in the fog: forward glow, softness, strength
  float rain, drizzle, rainv[3], rainc[3], raink, shutter, camv[3];  // rain: 0..1 | slow drizzle 0..1 | wind and fall speed (units per second) | light of the night on a drop | brightness | seconds of one streak | speed of the camera
  float nm, nl, nh;                                              // number of movers and lamps | height of the picture above which nothing is made (not used)
} Par;
// ================================================================= noise
static inline uint32_t hs(uint32_t x,uint32_t y,uint32_t z,uint32_t s){ uint32_t h=x*374761393u+y*668265263u+z*2246822519u+s*3266489917u; h=(h^(h>>15))*2246822519u; h=(h^(h>>13))*3266489917u; return h^(h>>16); }
static inline float hf(uint32_t h){return (h>>8)*(1.f/16777216.f);}
typedef struct { uint32_t*d; int lg; float mean,sd; float n[16]; int off[16],sh[16]; } Vol;      // 4 neighbours (x, x+1, y, y+1) live in one number: one place = 2 fetches; smaller copies follow
static Vol VB,VD; static uint32_t*MP; enum{MLG=9}; static float BN[64*64];
static float perlin(float x,float y,float z,int per,uint32_t s){ int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z); float a=x-X,b=y-Y,c=z-Z,r=0; float u=a*a*a*(a*(a*6-15)+10),v=b*b*b*(b*(b*6-15)+10),w=c*c*c*(c*(c*6-15)+10);
  for(int k=0;k<8;k++){ int i=k&1,j=(k>>1)&1,l=k>>2; uint32_t h=hs((X+i+per*8)%per,(Y+j+per*8)%per,(Z+l+per*8)%per,s)&15; float p=a-i,q=b-j,t=c-l; float U=h<8?p:q,V=h<4?q:(h==12||h==14?p:t); float g=((h&1)?-U:U)+((h&2)?-V:V); r+=g*(i?u:1-u)*(j?v:1-v)*(l?w:1-w); } return r; }
static float*wpts(int c,uint32_t s){ float*p=malloc(sizeof(float)*3*c*c*c); for(int z=0;z<c;z++)for(int y=0;y<c;y++)for(int x=0;x<c;x++)for(int k=0;k<3;k++) p[((z*c+y)*c+x)*3+k]=.08f+.84f*hf(hs(x,y,z,s*7+k)); return p; }
static inline float worley(const float*P,int c,float x,float y,float z){ int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z); float best=9; x-=X; y-=Y; z-=Z;      // 1 on the points, 0 far from them: round bumps with sharp creases
  for(int k=-1;k<2;k++){ int zz=((Z+k)%c+c)%c; for(int j=-1;j<2;j++){ int yy=((Y+j)%c+c)%c; for(int i=-1;i<2;i++){ int xx=((X+i)%c+c)%c; const float*q=P+((zz*c+yy)*c+xx)*3; float a=q[0]+i-x,b=q[1]+j-y,d=q[2]+k-z; float r=a*a+b*b+d*d; if(r<best) best=r; } } } best=1-best; return best<0?0:best; }
static void volpack(Vol*V,float*v,int lg){ int n=1<<lg; size_t tot=0; for(int l=lg;l>=2;l--) tot+=(size_t)1<<(3*l); V->d=aligned_alloc(64,((tot+16)*4+63)&~63ull); V->lg=lg; size_t o=0; double s=0,s2=0; for(size_t i=0;i<(size_t)n*n*n;i++){ s+=v[i]; s2+=v[i]*v[i]; } s/=(double)n*n*n; V->mean=s; V->sd=sqrt(s2/((double)n*n*n)-s*s);
  for(int m=0;m<16;m++){ int l=lg-m; if(l<2){ V->off[m]=V->off[m-1]; V->sh[m]=V->sh[m-1]; V->n[m]=V->n[m-1]; continue; } int N=1<<l; V->off[m]=(int)o; V->sh[m]=l; V->n[m]=N; uint32_t*d=V->d+o;
    #define B8(x,y) ((uint32_t)(satf(v[(((size_t)z*N)+((y)&(N-1)))*N+((x)&(N-1))])*255.f+.5f))
    #pragma omp parallel for
    for(int z=0;z<N;z++)for(int y=0;y<N;y++)for(int x=0;x<N;x++) d[((size_t)z*N+y)*N+x]=B8(x,y)|B8(x+1,y)<<8|B8(x,y+1)<<16|B8(x+1,y+1)<<24;
    o+=(size_t)N*N*N; if(l>2){ int H=N/2; for(int z=0;z<H;z++)for(int y=0;y<H;y++)for(int x=0;x<H;x++){ float q=0; for(int k=0;k<8;k++) q+=v[(((size_t)(2*z+(k>>2))*N)+2*y+((k>>1)&1))*N+2*x+(k&1)]; v[((size_t)z*H+y)*H+x]=q/8; } } } }
static void stretch(float*v,size_t n,float lo,float hi){ // push the values into 0..1 so that no bit is wasted
  float a=1e9,b=-1e9; double s=0,q=0; for(size_t i=0;i<n;i++){ s+=v[i]; q+=v[i]*v[i]; } s/=n; q=sqrt(q/n-s*s); a=s-lo*q; b=s+hi*q;
  #pragma omp parallel for
  for(size_t i=0;i<n;i++) v[i]=satf((v[i]-a)/(b-a)); }
void noise_make(int seed){ if(VB.d) return; uint32_t s=seed*101+7;
  { // big shapes: heaps on heaps on heaps (round tops, sharp creases), pushed around a little by soft noise so that no cell looks like a cell
    int lg=7,n=1<<lg; float*v=malloc(sizeof(float)*n*n*n); float*w[4]; int c[4]={4,9,19,37}; for(int o=0;o<4;o++) w[o]=wpts(c[o],s+o*13);
    #pragma omp parallel for schedule(dynamic,2)
    for(int z=0;z<n;z++)for(int y=0;y<n;y++)for(int x=0;x<n;x++){ float p[3]={(float)x/n,(float)y/n,(float)z/n},d[3]; for(int k=0;k<3;k++) d[k]=.052f*perlin(p[0]*4,p[1]*4,p[2]*4,4,s+50+k)+.020f*perlin(p[0]*9,p[1]*9,p[2]*9,9,s+60+k); for(int k=0;k<3;k++) p[k]+=d[k]+1;
      float a=0,g=1,sum=0; for(int o=0;o<4;o++){ float q=worley(w[o],c[o],p[0]*c[o],p[1]*c[o],p[2]*c[o]); a+=g*q; sum+=g; g*=.47f; } float r=perlin(p[0]*3,p[1]*3,p[2]*3,3,s+70)+.5f*perlin(p[0]*7,p[1]*7,p[2]*7,7,s+71); v[((size_t)z*n+y)*n+x]=a/sum+.34f*r; }
    for(int o=0;o<4;o++) free(w[o]); stretch(v,(size_t)n*n*n,2.7f,2.7f); volpack(&VB,v,lg); free(v); }
  { // fine edges: torn, curly wisps (soft noise folded by itself)
    int lg=6,n=1<<lg; float*v=malloc(sizeof(float)*n*n*n); int c[3]={4,9,17}; float*w[3]; for(int o=0;o<3;o++) w[o]=wpts(c[o],s+90+o*13);
    #pragma omp parallel for schedule(dynamic,2)
    for(int z=0;z<n;z++)for(int y=0;y<n;y++)for(int x=0;x<n;x++){ float p[3]={(float)x/n,(float)y/n,(float)z/n},d[3]; for(int k=0;k<3;k++) d[k]=.13f*perlin(p[0]*3,p[1]*3,p[2]*3,3,s+20+k)+.05f*perlin(p[0]*7,p[1]*7,p[2]*7,7,s+30+k); for(int k=0;k<3;k++) p[k]+=d[k]+1;
      float a=0,g=1; for(int o=0;o<3;o++){ a+=g*worley(w[o],c[o],p[0]*c[o],p[1]*c[o],p[2]*c[o]); g*=.55f; } float r=0; g=1; int f=5; for(int o=0;o<3;o++){ r+=g*(1-2.2f*fabsf(perlin(p[0]*f,p[1]*f,p[2]*f,f,s+40+o))); g*=.5f; f=f*2-1; } v[((size_t)z*n+y)*n+x]=.55f*a/2.2f+.45f*r/1.75f; }
    for(int o=0;o<3;o++) free(w[o]); stretch(v,(size_t)n*n*n,2.6f,2.6f); volpack(&VD,v,lg); free(v); }
  { // map seen from above, 4 things in one number: hills | waves under the ceiling | how puffy | holes
    int n=1<<MLG; MP=aligned_alloc(64,(size_t)n*n*4); float*t=malloc(sizeof(float)*n*n*4);
    #pragma omp parallel for
    for(int y=0;y<n;y++)for(int x=0;x<n;x++){ float u=(float)x/n,v=(float)y/n; float wx=.045f*perlin(u*5,v*5,.3f,5,s+1)+.012f*perlin(u*14,v*14,.3f,14,s+3),wy=.045f*perlin(u*5,v*5,.7f,5,s+2)+.012f*perlin(u*14,v*14,.3f,14,s+4); float a=u+wx+1,b=v+wy+1;
      float hl=0,g=1; int f=3; for(int o=0;o<5;o++){ hl+=g*perlin(a*f,b*f,.5f+o,f,s+100+o); g*=.52f; f=f*2+(o&1); }
      float un=0; g=1; f=9; for(int o=0;o<3;o++){ float q=perlin(a*f,b*f,.4f,f,s+110+o); un+=g*(1-2.4f*fabsf(q)); g*=.45f; f=f*2+1; }      // long rolls with sharp folds, like the underside of a storm
      float pf=perlin(a*5,b*5,.2f,5,s+120)+.5f*perlin(a*11,b*11,.2f,11,s+121),ho=perlin(a*6,b*6,.2f,6,s+130)+.6f*perlin(a*15,b*15,.2f,15,s+131)+.35f*perlin(a*31,b*31,.2f,31,s+132); float*q=t+((size_t)y*n+x)*4; q[0]=hl; q[1]=un; q[2]=pf; q[3]=ho; }
    for(int k=0;k<4;k++){ double m=0,q=0; for(int i=0;i<n*n;i++){ m+=t[i*4+k]; q+=t[i*4+k]*t[i*4+k]; } m/=n*n; q=sqrt(q/(n*n)-m*m); for(int i=0;i<n*n;i++) t[i*4+k]=satf(.5f+(t[i*4+k]-m)/(5.2f*q)); }
    for(int i=0;i<n*n;i++){ uint32_t r=0; for(int k=0;k<4;k++) r|=(uint32_t)(t[i*4+k]*255+.5f)<<(8*k); MP[i]=r; } free(t); }
  { // blue noise 64 x 64 (void and cluster): neighbours always get very different numbers
    enum{N=64,Q=N*N}; static float e[Q]; static unsigned char on[Q]; static int rk[Q]; static float G[Q]; for(int y=0;y<N;y++)for(int x=0;x<N;x++){ int a=x>N/2?N-x:x,b=y>N/2?N-y:y; G[y*N+x]=expf(-(a*a+b*b)/(2*1.9f*1.9f)); } memset(e,0,sizeof e); memset(on,0,sizeof on);
    #define PUT(i,sg) { int px=(i)%N,py=(i)/N; for(int y=0;y<N;y++)for(int x=0;x<N;x++) e[y*N+x]+=(sg)*G[((y-py)&(N-1))*N+((x-px)&(N-1))]; }
    int cnt=0; for(uint32_t i=0;cnt<Q/10;i++){ int p=hs(i,3,5,s)%Q; if(!on[p]){ on[p]=1; cnt++; PUT(p,1); } }
    for(int it=0;it<2000;it++){ int a=-1,b=-1; for(int i=0;i<Q;i++){ if(on[i]&&(a<0||e[i]>e[a])) a=i; } on[a]=0; PUT(a,-1); for(int i=0;i<Q;i++){ if(!on[i]&&(b<0||e[i]<e[b])) b=i; } on[b]=1; PUT(b,1); if(a==b) break; }
    static unsigned char on0[Q]; static float e0[Q]; memcpy(on0,on,sizeof on); memcpy(e0,e,sizeof e); for(int r=cnt-1;r>=0;r--){ int a=-1; for(int i=0;i<Q;i++) if(on[i]&&(a<0||e[i]>e[a])) a=i; on[a]=0; PUT(a,-1); rk[a]=r; }
    memcpy(on,on0,sizeof on); memcpy(e,e0,sizeof e); for(int r=cnt;r<Q;r++){ int b=-1; for(int i=0;i<Q;i++) if(!on[i]&&(b<0||e[i]<e[b])) b=i; on[b]=1; PUT(b,1); rk[b]=r; } for(int i=0;i<Q;i++) BN[i]=(rk[i]+.5f)/Q; } }
void noise_info(float*o){ o[0]=VB.mean; o[1]=VB.sd; o[2]=VD.mean; o[3]=VD.sd; }
// one place in a volume; x, y, z in periods, mip = which smaller copy
FN F vol(const Vol*V,F x,F y,F z,I mip){ F n=tabf(V->n,mip); I sh=tabi(V->sh,mip),of=tabi(V->off,mip); F h=K(.5f); x=x*n-h; y=y*n-h; z=z*n-h; F fx=vflo(x),fy=vflo(y),fz=vflo(z); I m=isub(vint(n),KI(1)); I ix=iand(vint(fx),m),iy=iand(vint(fy),m),iz=iand(vint(fz),m),jz=iand(iadd(iz,KI(1)),m);
  I row=iadd(ior(ishl(iy,sh),ix),of),s2=iadd(sh,sh); I a=gat(V->d,iadd(row,ishl(iz,s2))),b=gat(V->d,iadd(row,ishl(jz,s2))); I w1=vint((y-fy)*K(32767.f)),w=ior(isub(KI(32767),w1),ishc(w1,16)),lo=KI(0x00ff00ff); F tx=x-fx;
  F a0=vflt(madd(iand(a,lo),w)),a1=vflt(madd(iand(ishr(a,8),lo),w)),b0=vflt(madd(iand(b,lo),w)),b1=vflt(madd(iand(ishr(b,8),lo),w)); a0=a0+tx*(a1-a0); b0=b0+tx*(b1-b0); return (a0+(z-fz)*(b0-a0))*K(1.f/(255.f*32767.f)); }
FN void map4(F x,F y,F*o){ float n=1<<MLG; x=x*K(n); y=y*K(n); F fx=vflo(x),fy=vflo(y),tx=x-fx,ty=y-fy; tx=tx*tx*(K(3)-K(2)*tx)*K(.5f)+tx*K(.5f); ty=ty*ty*(K(3)-K(2)*ty)*K(.5f)+ty*K(.5f); I m=KI((1<<MLG)-1),x0=iand(vint(fx),m),y0=iand(vint(fy),m),x1=iand(iadd(x0,KI(1)),m),y1=iand(iadd(y0,KI(1)),m); y0=ishc(y0,MLG); y1=ishc(y1,MLG);
  I a=gat(MP,ior(y0,x0)),b=gat(MP,ior(y0,x1)),c=gat(MP,ior(y1,x0)),d=gat(MP,ior(y1,x1)); F w11=tx*ty,w01=tx-w11,w10=ty-w11,w00=K(1)-tx-w10; I q=KI(255);
  for(int k=0;k<4;k++) o[k]=(vflt(iand(ishr(a,8*k),q))*w00+vflt(iand(ishr(b,8*k),q))*w01+vflt(iand(ishr(c,8*k),q))*w10+vflt(iand(ishr(d,8*k),q))*w11)*K(1.f/255.f); }
// ================================================================= things that move through the clouds and the fog
enum{NMV=24}; // a[3] b[3] ra rb v[3] push gap skin drag swirl | made by setup: axis[3], reach, bound middle[3], bound radius
typedef struct { const Par*P; const float*mv; int nm; const float*lamp; int nl; float P1,P2,P3,A1,A2,A3,W,top0,bot0,hl,ub,floorz,floorw,can,tow,mb,md,l1,l2,l3,sig,za,zb,ga,gb,c1,s1,c2,s2; const struct Grid_*G; int cull[64],nc; float ph[4][16]; } Cx;
#define V3(n) F n##x,F n##y,F n##z
typedef struct { F x,y,z,s,skin,wd; } Moved;      // where the cloud that is here now would have been without the monster | distance to its skin | rest of cloud hanging on it
FN Moved moved(const Cx*c,F x,F y,F z){ Moved r; F sw=K(1e-9f),dx=K(0),dy=K(0),dz=K(0),best=K(1e6f),sk=K(0),wd=K(1e6f);
  for(int q=0;q<c->nc;q++){ const float*m=c->mv+c->cull[q]*NMV; F ax=x-K(m[0]),ay=y-K(m[1]),az=z-K(m[2]); float bx=m[3]-m[0],by=m[4]-m[1],bz=m[5]-m[2],bb=bx*bx+by*by+bz*bz+1e-6f; F h=sat((ax*K(bx)+ay*K(by)+az*K(bz))*K(1/bb)); F qx=ax-K(bx)*h,qy=ay-K(by)*h,qz=az-K(bz)*h; F d2=qx*qx+qy*qy+qz*qz+K(1e-4f),d=vsqrt(d2),ra=K(m[6])+K(m[7]-m[6])*h,s=d-ra;
    M nr=lt(s,K(m[19])); if(!any(nr)) continue; F u=sat(s*K(1/m[19])),win=K(1)-u*u; win=win*win; win=sel(nr,win,K(0)); F R=ra*K(m[11]),d0=vsqrt(vmax(d2-R*R*win,d2*K(.02f))),k=d0/d; F e=vexp(-vmax(s,K(0))/(ra*K(.65f)+K(5)))*win;
    // turn around the axis, and get dragged along
    F an=e*K(m[15]),sn=vsin(an),cs=vcos(an); F X=K(m[16]),Y=K(m[17]),Z=K(m[18]); F cx=Y*qz-Z*qy,cy=Z*qx-X*qz,cz=X*qy-Y*qx; F nx=(qx*cs+cx*sn)*k,ny=(qy*cs+cy*sn)*k,nz=(qz*cs+cz*sn)*k; float vl=sqrtf(m[8]*m[8]+m[9]*m[9]+m[10]*m[10])+1e-6f; F dr=e*K(-m[14]/vl);
    F w=vmax(K(1)-u,K(0)); w=w*w; w=w*w; w=w*w+K(1e-7f); dx=dx+w*(nx-qx+dr*K(m[8])); dy=dy+w*(ny-qy+dr*K(m[9])); dz=dz+w*(nz-qz+dr*K(m[10])); sw=sw+w; best=vmin(best,s-K(m[12])); F sw_=K(1.1f)+ra*K(.075f),sr=vmax(s,K(0))/sw_,sv=K(m[13])*sr*vexp(K(1.f)-sr); sk=vmax(sk,sv); wd=vmin(wd,sel(lt(K(.03f),sv),sw_,K(1e6f)));
  }
  F i=K(1)/sw; r.x=x+dx*i; r.y=y+dy*i; r.z=z+dz*i; r.s=best; r.skin=sk; r.wd=wd; return r; }
// soft change from one copy of the volume to the next smaller one (no dots, no jumps); level < 0 = the finest
FN F volm(const Vol*V,F x,F y,F z,F level){ F l=clamp(level,0,5),m=vflo(l),fr=l-m; I i=vint(m); F a=vol(V,x,y,z,i); if(any(lt(K(.02f),fr))) a=mix(a,vol(V,x,y,z,iadd(i,KI(1))),fr); return a; }
// ================================================================= the clouds: > 0 inside, about the distance to the surface in units
FN I mipof(F lod,float base,F j){ return imin(imax(vint(lod-K(base)+j+K(8.f)),KI(8)),KI(13)); }        // +8 keeps the number positive
typedef struct { F mp[4],dx,dy,dz,gap,sk,wd,top,bot,pf,tw,hole; } Spot;      // everything that changes slowly from place to place: found once per step, used again for the light samples around it
FN void spot(const Cx*c,F x,F y,F z,Spot*s){ const Par*P=c->P; s->dx=s->dy=s->dz=K(0); s->gap=s->wd=K(1e6f); s->sk=K(0); if(c->nc){ Moved m=moved(c,x,y,z); s->dx=m.x-x; s->dy=m.y-y; s->dz=m.z-z; s->gap=m.s; s->sk=m.skin; s->wd=m.wd; x=m.x; y=m.y; }
  F*mp=s->mp; map4((x-K(P->wind[0]*P->T))*K(c->mb),(y-K(P->wind[1]*P->T))*K(c->mb),mp); s->top=K(c->top0)+K(c->hl)*(mp[0]-K(.5f))-K(c->can)*smooth((mp[1]-K(.60f))*K(1/.34f)); s->bot=K(c->bot0)+K(c->ub)*(mp[1]-K(.5f)); s->pf=K(.42f)+K(1.16f)*mp[2]; s->hole=vmax(mp[3]-K(P->cover*1.25f-.25f),K(0)); s->tw=K(0);
  if(c->tow>0){ F ax=x-K(P->townx),ay=y-K(P->towny),r=sat((ax*ax+ay*ay-K(480.f*480.f))*K(1.f/(1100.f*1100.f))); if(any(lt(K(0),r))){ F tw=smooth((mp[2]-K(.58f))*K(3.1f))*r; s->tw=tw*K(c->tow); s->pf=s->pf+tw*K(1.1f); } } }
// > 0 inside. fine 0: only the big heaps, 1: small heaps too, 2: torn edges too. thin[0] = shreds that hang on the monster, thin[1], thin[2] = longest step that is allowed near it
FN F shape(const Cx*c,const Spot*s,F x,F y,F z,F lod,F j,int fine,F*thin){ const Par*P=c->P; F z0=z; x=x+s->dx; y=y+s->dy; z=z+s->dz; F X=x-K(P->wind[0]*P->T),Y=y-K(P->wind[1]*P->T); F a=s->top-z,b=z-s->bot,q=vmax(K(8)-vabs(a-b),K(0)),f=vmin(a,b)-q*q*K(1.f/32); f=f+vmin(s->tw,vmax(b,K(0)))-vmax(z-K(P->z1+c->tow),K(0))*K(.8f)-vmax(K(P->z0)-z,K(0))*K(.6f);
  F ev=K(P->boil*P->T),x1=X*K(c->c1)-Y*K(c->s1),y1=X*K(c->s1)+Y*K(c->c1),z1=z*K(1.12f)+ev; float i1=1/c->P1; F n1=volm(&VB,x1*K(i1),y1*K(i1),z1*K(i1),lod-K(c->l1))-K(VB.mean); f=f+K(c->A1)*s->pf*n1-s->hole*K(95.f);
  // the misty floor between the heaps keeps the deck closed; cover < 1 tears holes into both
  F fl=K(c->floorw)*(K(.45f)+K(1.1f)*s->mp[2])-vabs(z-K(c->floorz)-K(c->ub*.6f)*(s->mp[1]-K(.5f))-K(c->hl*.16f)*(s->mp[0]-K(.5f)))*K(.8f)+K(c->A1*.42f)*n1-s->hole*K(140.f),e_=vmax(K(4)-vabs(f-fl),K(0)); f=vmax(f,fl)+e_*e_*K(1.f/16);
  if(fine>0&&any(lt(vabs(f),K(c->A2+c->A3)))){ F x2=X*K(c->c2)-Y*K(c->s2),y2=X*K(c->s2)+Y*K(c->c2),z2=z*K(1.05f)+ev*K(1.7f)+x*K(.08f); float i2=1/c->P2; f=f+K(c->A2)*s->pf*(volm(&VB,x2*K(i2),y2*K(i2),z2*K(i2),lod-K(c->l2))-K(VB.mean));
    if(fine>1&&any(lt(lod,K(c->l3+4.4f)))){ float i3=1/c->P3; F e=ev*K(2.6f),x3=x1+y2*K(.35f)+e,y3=y1-e*K(.5f),z3=z2+x2*K(.2f),n3=volm(&VD,x3*K(i3),y3*K(i3),z3*K(i3),lod-K(c->l3))-K(VD.mean),tp=sat((z-K(c->floorz))*K(1/(c->top0-c->floorz+1e-3f))); f=f+K(c->A3)*(mix(K(-1.f),K(.62f),tp)*n3-K(.16f));      // round knobs on top, torn shreds below
      F u=K(-.4f)-lod; if(any(lt(K(0),u))){ float i4=4.3f*i3; f=f-K(c->A3*.42f)*(vol(&VD,(y3+z3*K(.4f)+e)*K(i4),(z3-x3*K(.3f))*K(i4),(x3+e)*K(i4),KI(0))-K(VD.mean))*sat(u*K(.8f)); } } }      // the finest shreds only close to the eye
  if(!c->nc) return f; F f0=f; f=vmin(f,s->gap); if(!thin) return f; F hz=sat((z0-K(P->z0-70.f))*K(1/75.f))*sat((K(P->z1+32.f)-z0)*K(1/30.f)); M air_=lt(K(.01f),hz),w=mand(air_,lt(K(.02f),s->sk)); thin[0]=K(0); thin[2]=sel(w,s->wd*K(.22f),K(1e6f)); thin[1]=sel(mor(air_,lt(K(-7.f),f0)),vabs(s->gap)*K(.4f),K(1e6f));
  if(any(w)){ F n=vol(&VD,X*K(.040f),Y*K(.040f),z*K(.011f)+ev*K(.06f),KI(0)),m=vol(&VD,(X+z*K(.25f))*K(.115f),(Y-z*K(.2f))*K(.115f),z*K(.030f)-ev*K(.1f),KI(0)); thin[0]=sel(w,s->sk*sat((n*K(.62f)+m*K(.38f)-K(.50f)+(hz-K(1))*K(.10f))*K(3.2f))*hz*K(.55f),K(0)); } return f; }
FN F fld(const Cx*c,F x,F y,F z,F lod,F j,int fine){ Spot s; spot(c,x,y,z,&s); return shape(c,&s,x,y,z,lod,j,fine,0); }
FN F dens(const Cx*c,F f,F z,F wm){ F w=K(c->W)*(K(1)-K(.52f)*sat((z-K(c->floorz))*K(1/(c->top0-c->floorz+1e-3f)))),u; w=vmax(w,wm); u=sat(f/w); return u*u*(K(1.6f)-K(.6f)*u); }
// ================================================================= light that reaches every place (5 nested boxes around the camera, tied to the world so that nothing flickers)
enum{GL=5,GN=192,GZ=28};
typedef struct Grid_ { uint32_t*d; float ox[GL],oy[GL],cell[GL],za,dz[GL],sx,sy,zr; } Grid; static Grid GR;
static void setup(Cx*c,const Par*P,const float*mv,const float*lamp){ memset(c,0,sizeof*c); c->P=P; c->mv=mv; c->nm=(int)P->nm; if(c->nm>64) c->nm=64; c->nc=c->nm; for(int i=0;i<c->nm;i++) c->cull[i]=i; c->lamp=lamp; c->nl=(int)P->nl; float H=P->z1-P->z0,cs=P->size*H/50.f;
  c->P1=310*cs; c->P2=77*cs; c->P3=21*cs; c->A1=34*cs*P->puff; c->A2=11*cs*P->puff; c->A3=6.5f*cs*P->wisp; c->W=4.2f*cs*P->soft; c->top0=P->z0+.60f*H; c->bot0=P->z0+.27f*H; c->hl=.95f*H*P->hills; c->ub=.40f*H; c->floorz=P->z0+.33f*H; c->floorw=.16f*H; c->can=.50f*H*P->hills; c->tow=1.5f*H*P->towers; c->mb=1/(2600*cs); c->sig=P->density; c->G=&GR;
  c->l1=log2f(c->P1/128); c->l2=log2f(c->P2/128); c->l3=log2f(c->P3/64); c->c1=cosf(.52f); c->s1=sinf(.52f); c->c2=cosf(-.83f); c->s2=sinf(-.83f); c->ga=P->z0-.36f*H; c->gb=P->z1+.22f*H; c->za=c->ga; c->zb=c->gb+c->tow; for(int i=0;i<c->nm;i++){ c->za=minf(c->za,P->z0-8-mv[i*NMV+14]*1.1f); c->zb=maxf(c->zb,P->z1+38); } }
static void trickle(const Grid*G,const float*D,float*A,float*t1,float*t2,float cell,float dz,float ka,int way){ // light of the sky trickles down, light of the town trickles up: layer by layer, spreading a little
  const int N=GN; size_t NN=(size_t)N*N; float sg=minf(.45f*dz*dz/(cell*cell),.24f),fx=(way?1:-1)*dz*G->sx/cell,fy=(way?1:-1)*dz*G->sy/cell; int ix=(int)floorf(fx),iy=(int)floorf(fy); float ax=fx-ix,ay=fy-iy;      // the slanted box moves by this much per layer
  for(int s=0;s<GZ;s++){ int k=way?s:GZ-1-s; float*o=A+NN*k; const float*dd=D+NN*k; if(s==0){ for(size_t i=0;i<NN;i++) o[i]=1; continue; } const float*pv=A+NN*(way?k-1:k+1);
    for(int j=0;j<N;j++){ int y0=j+iy,y1=y0+1; y0=y0<0?0:y0>N-1?N-1:y0; y1=y1<0?0:y1>N-1?N-1:y1; const float*r0=pv+(size_t)y0*N,*r1=pv+(size_t)y1*N; float*q=t1+(size_t)j*N; int a=maxf(0,-ix),b=minf(N,N-1-ix); for(int i=0;i<N;i++) if(i<a||i>=b){ int x0=i+ix,x1=x0+1; x0=x0<0?0:x0>N-1?N-1:x0; x1=x1<0?0:x1>N-1?N-1:x1; q[i]=(r0[x0]*(1-ax)+r0[x1]*ax)*(1-ay)+(r1[x0]*(1-ax)+r1[x1]*ax)*ay; } const float*u=r0+ix,*v=r1+ix; float w00=(1-ax)*(1-ay),w01=ax*(1-ay),w10=(1-ax)*ay,w11=ax*ay; for(int i=a;i<b;i++) q[i]=u[i]*w00+u[i+1]*w01+v[i]*w10+v[i+1]*w11; }
    for(int j=0;j<N;j++){ const float*q=t1+(size_t)j*N; float*w=t2+(size_t)j*N; w[0]=q[0]; w[N-1]=q[N-1]; for(int i=1;i<N-1;i++) w[i]=q[i]+sg*(q[i-1]-2*q[i]+q[i+1]); }
    for(int j=0;j<N;j++){ int a=j?j-1:0,b=j<N-1?j+1:N-1; const float*q=t2+(size_t)j*N,*u=t2+(size_t)a*N,*v=t2+(size_t)b*N; float*w=o+(size_t)j*N; const float*e=dd+(size_t)j*N; for(int i=0;i<N;i+=16){ F r=ld(q+i); r=r+K(sg)*(ld(u+i)-K(2)*r+ld(v+i)); st(w+i,r*vexp(-ld(e+i)*K(ka))); } } } }
static void one_level(const Cx*c0,int l){ const Par*P=c0->P; Grid*G=&GR; float cell=G->cell[l]; const int N=GN; size_t NN=(size_t)N*N; uint32_t*d=G->d+(size_t)l*NN*GZ; static float*pl; if(!pl) pl=aligned_alloc(64,NN*(GZ*4+4)*4); float*D=pl,*Mo=D+NN*GZ,*Up=Mo+NN*GZ,*Dn=Up+NN*GZ,*t1=Dn+NN*GZ; float Lz=maxf(P->moon[2],.12f),dz=G->dz[l]; F lod=K(log2f(cell*.8f)); const float*L=P->moon;
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<N;j++){ Cx cx=*c0; float X[16]; for(int q=0;q<16;q++) X[q]=q*cell; F xs=ld(X); if(l>2){ cx.nc=0; for(int q=0;q<c0->nm;q++) if(c0->mv[q*NMV+19]>cell) cx.cull[cx.nc++]=q; }
    for(int i=0;i<N;i+=16) for(int k=0;k<GZ;k++){ float z=G->za+k*dz; F x=K(G->ox[l]+i*cell+(z-G->zr)*G->sx)+xs,y=K(G->oy[l]+j*cell+(z-G->zr)*G->sy); st(D+((size_t)k*N+j)*N+i,dens(&cx,fld(&cx,x,y,K(z),lod,K(0),l<2),K(z),K(cell*.25f))); }
    // the straight line to the moon is a straight line up in this slanted box
    float st_=dz/Lz*P->density*.5f; F tau[GN/16]; for(int i=0;i<N/16;i++) tau[i]=K(0); for(int k=GZ-1;k>=0;k--) for(int i=0;i<N/16;i++){ F a=ld(D+((size_t)k*N+j)*N+i*16); if(k<GZ-1) a=a+ld(D+((size_t)(k+1)*N+j)*N+i*16); tau[i]=tau[i]+a*K(st_); st(Mo+((size_t)k*N+j)*N+i*16,tau[i]); }
    // shadow of the monster on the clouds
    for(int q=0;q<c0->nm&&l<4;q++){ const float*m=c0->mv+q*NMV; float e[3]={m[3]-m[0],m[4]-m[1],m[5]-m[2]},el=e[0]*L[0]+e[1]*L[1]+e[2]*L[2],ep[3]; for(int k=0;k<3;k++) ep[k]=e[k]-L[k]*el; float ee=ep[0]*ep[0]+ep[1]*ep[1]+ep[2]*ep[2]+1e-6f,rm=maxf(m[6],m[7]),soft=maxf(rm*.14f,cell*.7f),ax=m[0]-(m[2]-G->zr)*G->sx,ay=m[1]-(m[2]-G->zr)*G->sy,bx=m[3]-(m[5]-G->zr)*G->sx,by=m[4]-(m[5]-G->zr)*G->sy,w=(rm+soft)/Lz*1.1f+cell; float yj=G->oy[l]+j*cell; if(yj<minf(ay,by)-w||yj>maxf(ay,by)+w) continue; int i0=(int)floorf((minf(ax,bx)-w-G->ox[l])/cell),i1=(int)ceilf((maxf(ax,bx)+w-G->ox[l])/cell); i0=i0<0?0:i0; i1=i1>N-1?N-1:i1;
      for(int k=0;k<GZ;k++){ float z=G->za+k*dz,y=yj+(z-G->zr)*G->sy; float*o=Mo+((size_t)k*N+j)*N; for(int i=i0;i<=i1;i++){ float x=G->ox[l]+i*cell+(z-G->zr)*G->sx,p[3]={x-m[0],y-m[1],z-m[2]},pp=p[0]*L[0]+p[1]*L[1]+p[2]*L[2],u[3]={p[0]-L[0]*pp,p[1]-L[1]*pp,p[2]-L[2]*pp},h=satf((u[0]*ep[0]+u[1]*ep[1]+u[2]*ep[2])/ee),a=u[0]-ep[0]*h,b=u[1]-ep[1]*h,cc=u[2]-ep[2]*h,ds=sqrtf(a*a+b*b+cc*cc),r=m[6]+(m[7]-m[6])*h,s=satf((r+soft-ds)/(2*soft)); s=s*s*(3-2*s)*satf((el*h-pp)/(r+1)+.5f); o[i]+=s*9.f; } } } }
  #pragma omp parallel for schedule(static,1)
  for(int way=0;way<2;way++) trickle(G,D,way?Dn:Up,t1+NN*2*way,t1+NN*(2*way+1),cell,dz,(way?.17f:.15f)*P->density*dz,way);
  #pragma omp parallel for
  for(int k=0;k<GZ;k++) for(size_t i=0;i<NN;i+=16){ size_t q=NN*k+i; F m=vexp(ld(Mo+q)*K(-.12f)),u=vsqrt(ld(Up+q)),e=vsqrt(ld(Dn+q)),r=ld(D+q),h=K(.5f),s=K(255.f); I v=ior(ior(vint(m*s+h),ishc(vint(u*s+h),8)),ior(ishc(vint(e*s+h),16),ishc(vint(r*s+h),24))); memcpy(d+q,&v,64); } }
void light_make(const Par*P,const float*mv,const float*lamp){ static size_t have=0; Cx c; setup(&c,P,mv,lamp); Grid*G=&GR; if(!have){ have=(size_t)GL*GN*GN*GZ*4+64; G->d=aligned_alloc(64,have); } G->za=c.ga; for(int l=0;l<GL;l++) G->dz[l]=(c.gb+(l>1?c.tow:0)-c.ga)/(GZ-1); G->zr=(P->z0+P->z1)*.5f; float Lz=maxf(P->moon[2],.12f); G->sx=P->moon[0]/Lz; G->sy=P->moon[1]/Lz;
  for(int l=0;l<GL;l++){ float cell=3.0f*(1<<l)*(l==4?1.5f:1.f); G->cell[l]=cell; float h=GN*cell*.5f; G->ox[l]=floorf((P->o[0]-h)/cell)*cell; G->oy[l]=floorf((P->o[1]-h)/cell)*cell; one_level(&c,l); } }
typedef struct { F m,u,d,c; } Lit;
FN Lit light_at(const Grid*G,F x,F y,F z,F ox,F oy){ // ox, oy = camera, to choose the box
  F sx=x-(z-K(G->zr))*K(G->sx),sy=y-(z-K(G->zr))*K(G->sy); F r=vmax(vabs(sx-ox),vabs(sy-oy)); float cl[16]={0},gx[16]={0},gy[16]={0},gz[16]={0}; for(int l=0;l<GL;l++){ cl[l]=1/G->cell[l]; gz[l]=1/G->dz[l]; gx[l]=G->ox[l]; gy[l]=G->oy[l]; }
  I lv=KI(0); for(int l=0;l<GL-1;l++) lv=iadd(lv,vint(sel(lt(K((GN*.5f-3)*G->cell[l]),r),K(1),K(0))));
  F kz=clamp((z-K(G->za))*tabf(gz,lv),0,GZ-1.001f),ic=tabf(cl,lv),fx=clamp((sx-tabf(gx,lv))*ic,0,GN-1.001f),fy=clamp((sy-tabf(gy,lv))*ic,0,GN-1.001f); F x0=vflo(fx),y0=vflo(fy),z0=vflo(kz); fx=fx-x0; fy=fy-y0; kz=kz-z0; I b=iadd(imul(iadd(imul(iadd(imul(lv,KI(GZ)),vint(z0)),KI(GN)),vint(y0)),KI(GN)),vint(x0)); I s0=KI(0),s1=s0; F w1=kz,w0=K(1)-kz; I lo=KI(0x00ff00ff); F gx0=K(1)-fx,gy0=K(1)-fy;
  for(int k=0;k<8;k++){ F w=((k&4)?w1:w0)*((k&2)?fy:gy0)*((k&1)?fx:gx0); I wi=vint(w*K(65535.f)); wi=ior(wi,ishc(wi,16)); I v=gat(G->d,iadd(b,KI((k&1)+((k>>1)&1)*GN+(k>>2)*GN*GN))); s0=add16(s0,mulhi(ishc(iand(v,lo),8),wi)); s1=add16(s1,mulhi(ishc(iand(ishr(v,8),lo),8),wi)); }
  I hm=KI(0xffff); F q=K(1.f/65280.f); Lit o; o.m=vflt(iand(s0,hm))*q; o.u=vflt(iand(s1,hm))*q; o.d=vflt(ishr(s0,16))*q; o.c=vflt(ishr(s1,16))*q; return o; }
// ================================================================= one bundle of 16 rays, from the eye into the picture
typedef struct { F S[3],T,fl, A[3],Ta,fa; } Ray;      // light and see-through at the far end | the same at the near end (for thin things in front, like ropes)
FN Ray ray0(void){ Ray r; for(int k=0;k<3;k++) r.S[k]=r.A[k]=K(0); r.T=r.Ta=K(1); r.fl=r.fa=K(0); return r; }
FN void behind(Ray*r,const Ray*q){ for(int k=0;k<3;k++){ r->S[k]=r->S[k]+r->T*q->S[k]; r->A[k]=r->A[k]+r->Ta*q->A[k]; } r->fl=r->fl+r->T*q->fl; r->fa=r->fa+r->Ta*q->fa; r->T=r->T*q->T; r->Ta=r->Ta*q->Ta; }
FN void add(Ray*r,F len,F near,F sig,const F*L,F fl){ // a piece of air: length, how much of it lies in front of the near end, thickness, its light
  F a=vexp(-sig*len),b=vexp(-sig*near),ka=r->T*(K(1)-a),kb=r->T*(K(1)-b); M m=lt(K(0),near); for(int k=0;k<3;k++){ r->A[k]=sel(m,r->S[k]+kb*L[k],r->A[k]); r->S[k]=r->S[k]+ka*L[k]; } r->fa=sel(m,r->fl+near*fl,r->fa); r->fl=r->fl+len*fl; r->Ta=sel(m,r->T*b,r->Ta); r->T=r->T*a; }
FN F hg(F c,float g){ F d=vmax(K(1+g*g)-K(2*g)*c,K(1e-4f)); return K(1-g*g)*vrsq(d)/d; }      // which way light goes on: 1 = the same everywhere
FN F town_at(const Par*P,F x,F y){ F a=(x-K(P->townx))*K(1/P->townr),b=(y-K(P->towny))*K(1/P->townr); F q=vrsq(K(1)+a*a+b*b); return q*q+K(.05f); }
// how much of the lightning arrives at a place in the cloud
static F flash_at(const Cx*c,F x,F y,F z,F j){ const Par*P=c->P; F lx=K(P->flashp[0])-x,ly=K(P->flashp[1])-y,lz=K(P->flashp[2])-z,r2=lx*lx+ly*ly+lz*lz+K(1),ir=vrsq(r2),r=r2*ir,tau=K(0),li=K(1); const int N=6; for(int i=0;i<N;i++){ F u=K((i+.5f)/N),pz=z+lz*u; M in=mand(lt(pz,K(c->zb)),lt(K(c->za),pz)); if(any(in)) tau=tau+sel(in,light_at(c->G,x+lx*u,y+ly*u,pz,K(P->o[0]),K(P->o[1])).c,K(0)); }
  for(int q=0;q<c->nm;q++){ const float*m=c->mv+q*NMV; float ex=m[3]-m[0],ey=m[4]-m[1],ez=m[5]-m[2],E=ex*ex+ey*ey+ez*ez+1e-4f; F rx=x-K(m[0]),ry=y-K(m[1]),rz=z-K(m[2]); F C_=lx*rx+ly*ry+lz*rz,B=lx*K(ex)+ly*K(ey)+lz*K(ez),f=rx*K(ex)+ry*K(ey)+rz*K(ez); F u=sat((B*f-C_*K(E))/vmax(r2*K(E)-B*B,K(1e-3f))),h=(B*u+f)*K(1/E); F h1=sat(h); u=sat((B*h1-C_)*ir*ir);
    F dx=rx+lx*u-K(ex)*h1,dy=ry+ly*u-K(ey)*h1,dz=rz+lz*u-K(ez)*h1,D=vsqrt(dx*dx+dy*dy+dz*dz),ra=K(m[6])+K(m[7]-m[6])*h1,so=K(1.2f)+ra*K(.12f)+r*u*K(.09f); li=li*(K(1)-K(.96f)*smooth((ra+so*K(.5f)-D)/so)); }
  tau=tau*r*K(P->density/N); F q=K(1)+r2*K(1/(P->flashr*P->flashr)); return K(8.0f)*vrsq(q)/q*(vexp(-tau*K(.32f))+K(.40f)*vexp(-tau*K(.08f))+K(.035f))*li; }
#ifdef COUNT
long cnt_it,cnt_hit,cnt_ray; void counts(long*o){ o[0]=cnt_it; o[1]=cnt_hit; o[2]=cnt_ray; cnt_it=cnt_hit=cnt_ray=0; }
#define CNT(x) __atomic_add_fetch(&x,1,__ATOMIC_RELAXED)
#else
#define CNT(x)
#endif
static void clouds(const Cx*c,const F*o,const F*d,F tn,F tf,F j,const F*ph,Ray*out){ const Par*P=c->P; F dz=d[2]; dz=sel(lt(K(0),dz),vmax(dz,K(1e-5f)),vmin(dz,K(-1e-5f))); F iz=K(1)/dz,ta=(K(c->za)-o[2])*iz,tb=(K(c->zb)-o[2])*iz,t=vmax(vmin(ta,tb),K(0)),te=vmin(vmin(vmax(ta,tb),tf),K(P->reach)); M act=lt(t,te),gone=mand(lt(dz,K(0)),mand(lt(K(P->reach*.98f),vmax(ta,tb)),lt(K(P->reach*.98f),tf))); if(!any(mor(act,gone))) return;
  float px=1.35f/P->f; F e0=K(.30f),ek=K(px*1.25f),dtp=K(0),fp=K(-1),jf=K(.80f)+K(.40f)*j,wt=K(0),ws=K(1e-6f),ld0=K(log2f(px)),Lx=K(P->moon[0]),Ly=K(P->moon[1]),Lz=K(P->moon[2]),ox=K(P->o[0]),oy=K(P->o[1]); F gr=K(1e6f); M first=act,back=lt(K(1),K(0)); int fly=P->flash>.002f,high=P->o[2]>.5f*(P->z0+P->z1); Ray q=ray0(); F ani=K(.45f)*vlog2(clamp(K(1)/vabs(dz),1,40));
  CNT(cnt_ray); for(int it=0;it<260&&any(act);it++){ CNT(cnt_it); F x=o[0]+d[0]*t,y=o[1]+d[1]*t,z=o[2]+d[2]*t,eps=vmax(e0,t*ek*(K(1)+t*K(1/1800.f))),lod=vlog2(vmax(t,K(1)))+ld0+sat((t-K(150))*K(1/500.f))*ani,thin[3]={K(0),K(1e6f),K(1e6f)},f; Spot sp; spot(c,x,y,z,&sp); f=shape(c,&sp,x,y,z,lod,j,2,thin); M in=lt(K(0),f);
    // came into a cloud with a big step: go back to its skin, then walk slowly
    back=mand(mand(act,in),mand(lt(fp,K(0)),mand(lt(eps*K(2.2f),dtp),mnot(back)))); if(any(back)){ t=sel(back,t-dtp*sat(f/vmax(f-fp,K(1e-3f))),t); dtp=sel(back,K(0),dtp); fp=sel(back,K(-.01f),fp); gr=sel(back,K(maxf(.30f,.42f/P->density)),gr); }
    M go=mand(act,mnot(back)); F Tm=K(fly?2e-6f:.012f); F dt=sel(in,vmin(vmax(eps,f*K(.38f)+eps*K(.5f)),K(maxf(1.1f/P->density,.8f))+eps),vmax(eps*K(1.4f),f*K(-.46f)))*jf; if(c->nc) dt=vmin(dt,vmin(thin[1],thin[2])+eps*K(.7f)); dt=vmin(vmin(sel(first,dt*j+K(.02f),dt),gr),te-t+K(.01f)); gr=sel(mand(go,in),gr*K(1.9f),gr); F wm=eps*K(1.15f),dn=dens(c,f,z,wm)+thin[0]; M hit=mand(go,mand(lt(K(.004f),dn),lt(Tm,q.T)));
    if(any(hit)){ CNT(cnt_hit); F sg=dn*K(P->density),a0=t-dtp*K(.5f),len=sel(le(te,t+dt+K(.02f)),dtp*K(.5f)+dt,(dtp+dt)*K(.5f)); len=sel(hit,len,K(0)); { F e=a0+len*K(.5f)/(K(1)+K(.5f)*sg*len)-t; e=sel(hit,e,K(0)); x=x+d[0]*e; y=y+d[1]*e; z=z+d[2]*e; }
      F ns=vmax(K(1.8f),eps*K(.8f)),tau=K(0),far=K(1.5f),dnn=K(0),upn=K(0); M nr=lt(eps,K(4.f));
      if(any(mand(nr,hit))){ F n2=ns*K(3.1f),f1=shape(c,&sp,x+Lx*ns,y+Ly*ns,z+Lz*ns,lod+K(1.2f),j,1,0),f2=shape(c,&sp,x+Lx*n2,y+Ly*n2,z+Lz*n2,lod+K(.7f),j,1,0); tau=sel(nr,(dens(c,f1,z+Lz*ns,wm)*K(1.9f)+dens(c,f2,z+Lz*n2,wm)*K(2.6f))*ns*K(P->density*P->crisp),K(0)); far=sel(nr,ns*K(4.5f),far);
        F h=vmax(K(2.0f),eps); if(high){ F u1=dens(c,shape(c,&sp,x,y,z+h,lod+K(.5f),j,1,0),z+h,wm),h2=h*K(2.8f),u2=dens(c,shape(c,&sp,x,y,z+h2,lod+K(1.5f),j,1,0),z+h2,wm); upn=sel(nr,(u1*K(1.0f)+u2*K(1.3f))*h*K(P->density*.42f),K(0)); } else dnn=sel(nr,dens(c,shape(c,&sp,x,y,z-h,lod+K(.5f),j,1,0),z-h,wm)*h*K(P->density*.6f),K(0)); }
      Lit g=light_at(c->G,x+Lx*far,y+Ly*far,z+Lz*far,ox+(j-K(.5f))*t*K(.12f),oy); tau=tau-vlog2(vmax(g.m,K(.002f)))*K(.69314718f/.12f); F Lm=K(0); float a=1,b=1; for(int k=0;k<4;k++){ Lm=Lm+K(a)*ph[k]*vexp(-tau*K(b)); a*=P->glow; b*=P->deep; }
      F U=g.u*g.u*vexp(-upn),D=g.d*g.d*vexp(-dnn),tw=town_at(P,x,y),L[3]; F in_=U*(K(1)-U)*K(4.f*P->inner)*(K(1)-K(.75f)*sat((z-K(c->floorz))*K(1/(c->top0-c->floorz+1e-3f)))); for(int k=0;k<3;k++) L[k]=K(P->moonc[k])*(Lm+in_)+K(P->sky[k])*U+(K(P->under[k])+K(P->town[k])*tw)*D; F fl=K(0);
      F Tb=q.T; if(fly){ F ks=vmax(sg*K(P->flashsee)*len,K(1e-5f)); fl=flash_at(c,x,y,z,j)*sg*vexp(vlog2(vmax(Tb,K(1e-9f)))*K(.69314718f*P->flashsee))*(K(1)-vexp(-ks))/ks; } add(&q,len,vmin(clamp(tn-a0,0,1e6f),len),sg,L,fl); F w=Tb-q.T; wt=wt+w*t; ws=ws+w; }
    fp=sel(go,f,fp); dtp=sel(go,dt,dtp); first=mand(first,mnot(go)); t=sel(go,t+dt,t); act=mand(act,lt(t,te)); act=mand(act,lt(K(fly?2e-6f:.015f),q.T)); }
  float ho=satf((P->o[2]-P->z0)/(P->z1-P->z0)); gone=mor(gone,act); if(any(gone)){ F g=sel(gone,q.T*K(maxf(ho,.3f)),K(0)); wt=wt+g*K(P->reach*3); ws=ws+g; q.T=q.T-g; }
  q.T=vmax(q.T-K(.015f),K(0))*K(1/.985f);
  M nw=mor(le(tf,tn*K(1.0005f)),lt(K(P->reach*.98f),tn)); for(int k=0;k<3;k++) q.A[k]=sel(nw,q.S[k],q.A[k]); q.Ta=sel(nw,q.T,q.Ta); q.fa=sel(nw,q.fl,q.fa);
  // the far haze in front of the clouds (seen from the street it is the colour of the fog)
  float hh=satf((P->o[2]-P->z0)/(P->z1-P->z0)); F tm=wt/ws,th=K(1)-(K(1)-vexp(-tm*K(P->hazed)*(K(1)+tm*tm*K(2.2f/(P->reach*P->reach)))))*K(.4f+.6f*hh),gl=K(.75f)+K(P->hazeg)*ph[1]; for(int k=0;k<3;k++){ F h=(K(P->haze[k]*hh)*gl+K(P->fogc[k]*(1-hh)*.8f))*(K(1)-th); q.A[k]=q.A[k]*th+h*(K(1)-q.Ta); q.S[k]=q.S[k]*th+h*(K(1)-q.T); } q.fl=q.fl*th; q.fa=q.fa*th; behind(out,&q); }
// the way to the sky above the clouds: thick haze at the horizon, almost nothing higher up
static void sky_haze(const Cx*c,const F*d,F tn,F tf,const F*ph,Ray*r){ const Par*P=c->P; float ho=satf((P->o[2]-P->z0)/(P->z1-P->z0)); M sky=lt(K(FAR_*.5f),tf); if(ho<=0||!any(sky)) return; F e=vmax(d[2],K(0))+K(.0015f); float up=expf(-maxf(P->o[2]-P->z1,0)/P->hazeh); F th=sel(sky,vexp(-vmin(K(P->hazed*P->hazeh*up*ho)/e,K(30.f))),K(1)),gl=K(.75f)+K(P->hazeg)*ph[1]; Ray q=ray0(); for(int k=0;k<3;k++) q.S[k]=K(P->haze[k])*gl*(K(1)-th); q.T=th; M nw=le(tf,tn*K(1.0005f)); for(int k=0;k<3;k++) q.A[k]=sel(nw,q.S[k],q.A[k]); q.Ta=sel(nw,q.T,q.Ta); behind(r,&q); }
// ================================================================= fog in the street and the lamps in it
FN F fogd(const Cx*c,F x,F y,F z,F lod){ const Par*P=c->P; F gap=K(1e6f); if(c->nc){ Moved m=moved(c,x,y,z); x=m.x; y=m.y; z=m.z; gap=m.s; } F h=vexp(-vmax(z-K(P->fogz),K(0))*K(1/P->fogh)); float T=P->T,i1=1/P->fogs,i2=2.7f/P->fogs; F X=x-K(P->fogw[0]*T),Y=y-K(P->fogw[1]*T),Z=z-K(P->fogw[2]*T);
  F n=vol(&VB,X*K(i1),Y*K(i1),(Z+K(T*.6f))*K(i1*1.5f),imin(imax(vint(lod-K(log2f(P->fogs/128))),KI(0)),KI(4))),m=vol(&VD,(X*K(.8f)+Y*K(.6f)+K(T*.9f))*K(i2),(Y*K(.8f)-X*K(.6f))*K(i2),(Z-K(T*.5f))*K(i2*1.4f),imin(imax(vint(lod-K(log2f(P->fogs/2.7f/64))),KI(0)),KI(3))); F q=vmax(K(1)+(n*K(.7f)+m*K(.3f)-K(.5f))*K(P->fogn*3.2f),K(.03f)); return h*q*smooth(gap*K(.45f)); }
FN F fogtau(const Par*P,F oz,F dz,F t){ F k=dz*K(1/P->fogh); k=sel(lt(vabs(k),K(1e-4f)),K(1e-4f),k); return vexp(-vmax(oz-K(P->fogz),K(0))*K(1/P->fogh))*(K(1)-vexp(-clamp(k*t,-9,60)))/k; }    // average fog on the way, exact
static void lamps(const Cx*c,const F*o,const F*d,F tn,F tf,F j,Ray*q){ const Par*P=c->P; M two=lt(tn*K(1.0005f),tf); float px=P->step/P->f; for(int i=0;i<c->nl;i++){ const float*l=c->lamp+i*16; if(l[3]+l[4]+l[5]<=1e-6f) continue; float w[3]={l[0]-P->o[0],l[1]-P->o[1],l[2]-P->o[2]},w2=w[0]*w[0]+w[1]*w[1]+w[2]*w[2],R=l[6]; F tc=K(w[0])*d[0]+K(w[1])*d[1]+K(w[2])*d[2],h2=vmax(K(w2)-tc*tc,K(1e-3f)); M m=lt(h2,K(R*R)); if(!any(m)) continue; F hf_=vsqrt(vmax(K(R*R)-h2,K(0))),a=vmax(tc-hf_,K(0)); m=mand(m,mand(lt(a,tf),lt(K(0),tc+hf_))); if(!any(m)) continue;
    F h=vsqrt(h2),ih=K(1)/h,dd=K(l[9])*d[0]+K(l[10])*d[1]+K(l[11])*d[2]; float od=-(w[0]*l[9]+w[1]*l[10]+w[2]*l[11]);
    for(int ps=0;ps<2;ps++){ M mm=ps?mand(m,two):m; if(!any(mm)) break; F b=vmin(tc+hf_,ps?tn:tf); mm=mand(mm,lt(a,b)); if(!any(mm)) continue; F A=vatan((a-tc)*ih),B=vatan((b-tc)*ih); const int N=w2<R*R*2.f?16:9; F s=K(0),st_=(B-A)*K(1.f/N); for(int n=0;n<N;n++){ F th=A+(K(n)+j)*st_,t=clamp(tc+h*vsin(th)/vmax(vcos(th),K(1e-3f)),0,1e5f); t=vmin(vmax(t,a),b); F e=t-tc,r2=h2+e*e,ir=vrsq(r2),r=r2*ir; F u=r2*K(1/(R*R)),win=vmax(K(1)-u,K(0)); win=win*win; F co=(dd*t+K(od))*ir,cn=smooth((co-K(l[7]))*K(1/maxf(l[8]-l[7],1e-3f))); cn=cn+(K(1)-cn)*K(l[12]);
        F I_=r2/(r2+K(l[13]*l[13]))*vexp(r*K(-3.4f/R))*win*cn*hg((tc-t)*ir,P->lampg); s=s+I_*fogd(c,o[0]+d[0]*t,o[1]+d[1]*t,o[2]+d[2]*t,vlog2(vmax(t,K(1)))+K(log2f(px)))*vexp(-fogtau(P,o[2],d[2],t)*K(P->fog))*sat(t*K(1/14.f)+K(.12f)); }
      s=sel(mm,s*st_*ih*K(P->fog*P->lampk*130.f),K(0)); for(int k=0;k<3;k++){ if(ps) q->A[k]=q->A[k]+s*K(l[3+k]); else { q->S[k]=q->S[k]+s*K(l[3+k]); q->A[k]=sel(two,q->A[k],q->A[k]+s*K(l[3+k])); } } } } }
static void fog(const Cx*c,const F*o,const F*d,F tn,F tf,F j,Ray*out){ const Par*P=c->P; if(P->fog<=0) return; Ray q=ray0(); F dz=d[2],sd=sel(lt(K(0),dz),vmax(dz,K(1e-4f)),vmin(dz,K(-1e-4f))); float zt=P->fogz+5.5f*P->fogh,px=P->step/P->f; F ex=(K(zt)-o[2])/sd,ta=K(0),te=vmin(tf,K(P->fogr)); M up=lt(K(0),dz); if(P->o[2]<zt) te=sel(up,vmin(te,ex),te); else { ta=sel(up,K(1e6f),ex); te=vmin(tf,ta+K(P->fogr)); }
  F L[3]={K(P->fogc[0]),K(P->fogc[1]),K(P->fogc[2])}; if(any(lt(ta,te))){ F len=vmax(te-ta,K(0)),pv=ta; const int N=18; for(int i=0;i<N;i++){ float u=(i+1.f)/N; F b=ta+len*K(u*(.35f+.65f*u)),t=mix(pv,b,j),dt=b-pv; F s=fogd(c,o[0]+d[0]*t,o[1]+d[1]*t,o[2]+dz*t,vlog2(vmax(t,K(1)))+K(log2f(px)))*K(P->fog); add(&q,dt,vmin(vmax(tn-pv,K(0)),dt),s,L,K(0)); pv=b; }
    F rest=fogtau(P,o[2],dz,vmin(tf,K(3e4f)))-fogtau(P,o[2],dz,te); rest=vmax(rest,K(0))*K(P->fog); M m=lt(te+K(.01f),tf); rest=sel(m,rest,K(0)); add(&q,K(1),sel(le(tf,tn*K(1.0005f)),K(1),K(0)),rest,L,K(0)); }
  M nw=le(tf,tn*K(1.0005f)); for(int k=0;k<3;k++) q.A[k]=sel(nw,q.S[k],q.A[k]); q.Ta=sel(nw,q.T,q.Ta); lamps(c,o,d,tn,tf,j,&q); behind(out,&q); }
// ================================================================= the small picture. near_, far_ = nearest and farthest thing in every small pixel; out = 10 pictures: A3 Ta fa S3 T fl
static void bundle(const Cx*C,const float*X,const float*Y,const float*Nr,const float*Fr,const float*Ji,float spread,float B[10][16]){ Cx c=*C; const Par*P=c.P; F a=ld(X),b=ld(Y),il=vrsq(K(1)+a*a+b*b),d[3],o[3],tn=ld(Nr),tf=ld(Fr),j=ld(Ji); for(int k=0;k<3;k++){ o[k]=K(P->o[k]); d[k]=(K(P->R[6+k])+a*K(P->R[k])+b*K(P->R[3+k]))*il; }
  // which monsters are near this bundle?
  float mt=minf(hmax(tf),P->reach),md[3]={hsum(d[0])/16,hsum(d[1])/16,hsum(d[2])/16},ml=1/sqrtf(md[0]*md[0]+md[1]*md[1]+md[2]*md[2]); for(int k=0;k<3;k++) md[k]*=ml; c.nc=0; for(int q=0;q<c.nm;q++){ const float*m=c.mv+q*NMV; float v[3]={m[20]-P->o[0],m[21]-P->o[1],m[22]-P->o[2]},t=v[0]*md[0]+v[1]*md[1]+v[2]*md[2]; t=t<0?0:t>mt?mt:t; float e=0; for(int k=0;k<3;k++){ float u=v[k]-md[k]*t; e+=u*u; } float r=m[23]+m[19]+t*spread; if(e<r*r) c.cull[c.nc++]=q; }
  F cs=d[0]*K(P->moon[0])+d[1]*K(P->moon[1])+d[2]*K(P->moon[2]),ph[4]; float g=1; for(int k=0;k<4;k++){ ph[k]=mix(hg(cs,P->gfwd*g),hg(cs,P->gback*g),K(P->wback)); g*=.5f; }
  Ray r=ray0(); int above=P->o[2]>.5f*(P->z0+P->z1); if(!above) fog(&c,o,d,tn,tf,j,&r); clouds(&c,o,d,tn,tf,j,ph,&r); if(above) fog(&c,o,d,tn,tf,j,&r); sky_haze(&c,d,tn,tf,ph,&r);
  for(int k=0;k<3;k++){ st(B[k],r.A[k]); st(B[5+k],r.S[k]); } st(B[3],r.Ta); st(B[4],r.fa); st(B[8],r.T); st(B[9],r.fl); }
static inline float shake(const Par*P,int x,int y){ float b=BN[(y&63)*64+(x&63)]+P->turn; return b-floorf(b); }
void march(const Par*P,const float*mv,const float*lamp,const float*near_,const float*far_,int w,int h,float*out){ Cx C; setup(&C,P,mv,lamp); size_t NN=(size_t)w*h; float st_=P->step;
  #pragma omp parallel for schedule(dynamic,2)
  for(int by=0;by<h;by+=4) for(int bx=0;bx<w;bx+=4){ float X[16],Y[16],N_[16],Fa[16],J[16],B[10][16]; for(int q=0;q<16;q++){ int x=bx+(q&3),y=by+(q>>2),xx=x<w?x:w-1,yy=y<h?y:h-1; X[q]=((x+.5f)*st_-P->cx)/P->f; Y[q]=(P->cy-(y+.5f)*st_)/P->f; N_[q]=near_[(size_t)yy*w+xx]; Fa[q]=far_[(size_t)yy*w+xx]; J[q]=shake(P,x,y); } bundle(&C,X,Y,N_,Fa,J,4.f*st_/P->f,B);
    for(int q=0;q<16;q++){ int x=bx+(q&3),y=by+(q>>2); if(x<w&&y<h) for(int k=0;k<10;k++) out[NN*k+(size_t)y*w+x]=B[k][q]; } } }
// places where the small picture is busy (sharp cloud edges, far heaps) are made again at full size. fine = 10 big pictures, wt = how much of it to use in every block of 8 x 8
float refine(const Par*P0,const float*mv,const float*lamp,const float*dg,const float*cov,int W,int H,const float*lo,int w,int h,float thr,float cap,float*fine,float*wt){ Par P_=*P0,*P=&P_; P->step=1; Cx C; setup(&C,P,mv,lamp); size_t NN=(size_t)w*h,MM=(size_t)W*H; int bw=(w+3)/4,bh=(h+3)/4; float fl=P->flash,dk=1-P->flashdark*satf(fl);
  #pragma omp parallel for schedule(static)
  for(int by=0;by<bh;by++) for(int bx=0;bx<bw;bx++){ float m=0; for(int y=by*4;y<by*4+4&&y<h-1;y++) for(int x=bx*4;x<bx*4+4&&x<w-1;x++){ size_t i=(size_t)y*w+x; float v[3]; size_t id[3]={i,i+1,i+w}; for(int k=0;k<3;k++){ float L=(lo[NN*5+id[k]]*.25f+lo[NN*6+id[k]]*.5f+lo[NN*7+id[k]]*.25f)*dk+fl*lo[NN*9+id[k]]; v[k]=L/(L+.20f); } float e=maxf(fabsf(v[1]-v[0]),fabsf(v[2]-v[0])),t=maxf(fabsf(lo[NN*8+i+1]-lo[NN*8+i]),fabsf(lo[NN*8+i+w]-lo[NN*8+i])); m=maxf(m,maxf(e,t*.12f)); } wt[by*bw+bx]=m; }
  int hist[256]={0},n=bw*bh,c=0,b=255; for(int i=0;i<n;i++) hist[(int)minf(wt[i]*1000,255)]++; for(;b>0;b--){ c+=hist[b]; if(c>cap*n) break; } thr=maxf(thr,(b+1)*.001f); int used=0; for(int i=0;i<n;i++){ float u=satf((wt[i]-thr)/(thr*.6f)); wt[i]=u*u*(3-2*u); used+=u>0; }
  #pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<n;i++) if(wt[i]>0){ int x0=(i%bw)*8,y0=(i/bw)*8; for(int s=0;s<4;s++){ int bx=x0+(s&1)*4,by=y0+(s>>1)*4; if(bx>=W||by>=H) continue; float X[16],Y[16],N_[16],Fa[16],J[16],B[10][16]; for(int q=0;q<16;q++){ int x=bx+(q&3),y=by+(q>>2),xx=x<W?x:W-1,yy=y<H?y:H-1; size_t k=(size_t)yy*W+xx; X[q]=(x+.5f-P->cx)/P->f; Y[q]=(P->cy-y-.5f)/P->f; N_[q]=cov[k]>.995f?FAR_:dg[k]; Fa[q]=cov[k]>.005f?FAR_:dg[k]; J[q]=shake(P,x,y); } bundle(&C,X,Y,N_,Fa,J,4.f/P->f,B);
      for(int q=0;q<16;q++){ int x=bx+(q&3),y=by+(q>>2); if(x<W&&y<H) for(int k=0;k<10;k++) fine[MM*k+(size_t)y*W+x]=B[k][q]; } } }
  // take the pixel grain away there as well
  int*li=malloc(sizeof(int)*(n+1)),m=0; for(int i=0;i<n;i++) if(wt[i]>0) li[m++]=i; float*nb=malloc(sizeof(float)*640*(m+1));
  #pragma omp parallel for schedule(static)
  for(int e=0;e<m;e++){ int bx=(li[e]%bw)*8,by=(li[e]/bw)*8; float*o=nb+640*e; memset(o,0,2560); for(int y=by;y<by+8&&y<H;y++) for(int x=bx;x<bx+8&&x<W;x++){ size_t i=(size_t)y*W+x; int q=(y-by)*8+x-bx; for(int l=0;l<2;l++){ const float*b=fine+MM*5*l; float c0=b[i]+b[MM+i]+b[2*MM+i]+fl*b[4*MM+i],il=1/(c0*.45f+.02f),s[5],w0=4; for(int k=0;k<5;k++) s[k]=4*b[MM*k+i]; for(int v=-1;v<2;v++) for(int u=-1;u<2;u++) if(u||v){ int X=x+u,Y=y+v; if(X<0||Y<0||X>=W||Y>=H||wt[(Y>>3)*bw+(X>>3)]<=0) continue; size_t j=(size_t)Y*W+X; float dz=(dg[j]-dg[i])/(dg[i]*.05f+.3f),dl=(b[j]+b[MM+j]+b[2*MM+j]+fl*b[4*MM+j]-c0)*il,g=((u&&v)?1.f:2.f)/(1+dl*dl+dz*dz); w0+=g; for(int k=0;k<5;k++) s[k]+=g*b[MM*k+j]; } for(int k=0;k<5;k++) o[(k+5*l)*64+q]=s[k]/w0; } } }
  #pragma omp parallel for schedule(static)
  for(int e=0;e<m;e++){ int bx=(li[e]%bw)*8,by=(li[e]/bw)*8; for(int k=0;k<10;k++) for(int y=by;y<by+8&&y<H;y++) for(int x=bx;x<bx+8&&x<W;x++) fine[MM*k+(size_t)y*W+x]=nb[640*e+k*64+(y-by)*8+x-bx]; }
  free(li); free(nb); return (float)used/n; }
// a cut through the clouds, to look at their shape
void slice(const Par*P,const float*mv,const float*lamp,const float*a,const float*u,const float*v,int w,int h,float*out){ Cx c; setup(&c,P,mv,lamp); 
  #pragma omp parallel for
  for(int y=0;y<h;y++) for(int x=0;x<w;x+=16){ float X[16]; for(int q=0;q<16;q++) X[q]=x+q; F s=ld(X),t=K((float)y),z=K(a[2])+s*K(u[2])+t*K(v[2]),px=K(a[0])+s*K(u[0])+t*K(v[0]),py=K(a[1])+s*K(u[1])+t*K(v[1]); st(out+(size_t)y*w+x,dens(&c,fld(&c,px,py,z,K(-3),K(0),2),z,K(0))); } }
// ================================================================= small pictures <-> the big picture
// geometry distance of every big pixel (sky seen through an edge gets the distance of its neighbour), nearest and farthest thing of every small pixel. cov = how much of the pixel is sky
void split(const float*dist,const float*cov,int W,int H,int st_,float*dg,float*near_,float*far_){ int w=(W+st_-1)/st_,h=(H+st_-1)/st_;
  #pragma omp parallel for
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; float d=dist[i]; if(d>=FAR_*.5f){ d=FAR_; if(cov[i]<.99f) for(int b=-1;b<2;b++) for(int a=-1;a<2;a++){ int X=x+a,Y=y+b; if(X>=0&&Y>=0&&X<W&&Y<H){ float e=dist[(size_t)Y*W+X]; if(e<d) d=e; } } } dg[i]=d; }
  #pragma omp parallel for
  for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float a=FAR_,b=0; for(int j=0;j<st_;j++) for(int i=0;i<st_;i++){ int X=x*st_+i,Y=y*st_+j; X=X<W?X:W-1; Y=Y<H?Y:H-1; size_t k=(size_t)Y*W+X; float n=cov[k]>.995f?FAR_:dg[k],f=cov[k]>.005f?FAR_:dg[k]; a=minf(a,n); b=maxf(b,f); } near_[(size_t)y*w+x]=a; far_[(size_t)y*w+x]=b; } }
static void calm(const float*near_,const float*far_,int w,int h,float*lo,float*tmp){ size_t NN=(size_t)w*h; // 3 x 3 mean over neighbours that look almost the same: takes away the grain of the walk, keeps all edges
  for(int l=0;l<2;l++){ const float*z=l?far_:near_; float*b=lo+NN*5*l;
    #pragma omp parallel for schedule(static)
    for(int y=0;y<h;y++) for(int x=0;x<w;x+=16){ float X[16]; for(int q=0;q<16;q++) X[q]=x+q<w?x+q:w-1; F xf=ld(X); I xi=vint(xf),i0=iadd(xi,KI(y*w)); F Z=(F)gat((const uint32_t*)z,i0),c[5],s[5],W=K(1); for(int k=0;k<5;k++){ c[k]=(F)gat((const uint32_t*)(b+NN*k),i0); s[k]=c[k]; } F lum=c[0]+c[1]+c[2]+c[4],il=K(1)/(lum*K(.16f)+K(.006f)),iz=K(1)/(Z*K(.03f)+K(.2f));
      for(int j=-1;j<2;j++){ int yy=y+j<0?0:y+j>h-1?h-1:y+j; for(int i=-1;i<2;i++) if(i||j){ I q=iadd(imin(imax(iadd(xi,KI(i)),KI(0)),KI(w-1)),KI(yy*w)); F v[5]; for(int k=0;k<5;k++) v[k]=(F)gat((const uint32_t*)(b+NN*k),q); F dl=(v[0]+v[1]+v[2]+v[4]-lum)*il,dt=(v[3]-c[3])*K(1/.10f),dz=((F)gat((const uint32_t*)z,q)-Z)*iz; F e=K(1)/(K(1)+dl*dl+dt*dt+dz*dz),g=e*e*K((i&&j)?.45f:.75f); W=W+g; for(int k=0;k<5;k++) s[k]=s[k]+g*v[k]; } }
      F iw=K(1)/W; float B[5][16]; int n=w-x<16?w-x:16; for(int k=0;k<5;k++){ st(B[k],s[k]*iw); memcpy(tmp+NN*(k+5*l)+(size_t)y*w+x,B[k],4*n); } } } memcpy(lo,tmp,NN*40); }
void calm_(const float*near_,const float*far_,int w,int h,float*lo,float*tmp){ calm(near_,far_,w,h,lo,tmp); }
FN void pick(const float*lo,size_t NN,const float*near_,const float*far_,const I*id,const F*wb,F D,F*Q){ F tol=K(1)/(D*K(.04f)+K(.3f)),sum=K(1e-9f); for(int k=0;k<5;k++) Q[k]=K(0); for(int t=0;t<4;t++) for(int l=0;l<2;l++){ F Dk=(F)gat((const uint32_t*)(l?far_:near_),id[t]); F e=(Dk-D)*tol,w=wb[t]*(vexp(-vmin(e*e,K(40.f)))+K(1e-6f)); sum=sum+w; const float*b=lo+NN*(l?5:0); for(int k=0;k<5;k++) Q[k]=Q[k]+w*(F)gat((const uint32_t*)(b+NN*k),id[t]); } sum=K(1)/sum; for(int k=0;k<5;k++) Q[k]=Q[k]*sum; }
// lo = 10 small pictures (A3 Ta fa S3 T fl), sil = small picture: how much of a big thing stands in the cloud here (for the black shapes in the lightning), t1 = room for 2 pictures
void join(const Par*P,const float*rgb,const float*env,const float*cov,const float*dg,const float*near_,const float*far_,const float*lo,const float*sil,const float*fine,const float*wt,int W,int H,float*out,float*t1){ int st_=(int)P->step,w=(W+st_-1)/st_,h=(H+st_-1)/st_; size_t NN=(size_t)w*h,MM=(size_t)W*H; int bw=(w+3)/4; float fc[3],dk=1-P->flashdark*satf(P->flash); for(int k=0;k<3;k++) fc[k]=P->flash*P->flashc[k]; float*air_=t1+(size_t)W*H*2; const float*G0=t1;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++){ float v=(y+.5f)/st_-.5f; int y0=(int)floorf(v); float fy=v-y0; int y1=y0+1; y0=y0<0?0:y0; y1=y1>h-1?h-1:y1; for(int x=0;x<W;x+=16){ float X[16]; int n=W-x<16?W-x:16; int ii[16]; for(int q=0;q<16;q++){ int xx=x+(q<n?q:n-1); X[q]=xx; ii[q]=xx; } F u=(ld(X)+K(.5f))*K(1.f/st_)-K(.5f),x0=vflo(u),fx=u-x0; I a=imax(vint(x0),KI(0)),b=imin(iadd(vint(x0),KI(1)),KI(w-1)); I id[4]={iadd(KI(y0*w),a),iadd(KI(y0*w),b),iadd(KI(y1*w),a),iadd(KI(y1*w),b)}; F g=K(1)-fx,wb[4]={g*K(1-fy),fx*K(1-fy),g*K(fy),fx*K(fy)};
    I px; memcpy(&px,ii,64); px=iadd(px,KI(y*W)); F cv=(F)gat((const uint32_t*)cov,px),d=(F)gat((const uint32_t*)dg,px); M geo=lt(cv,K(.995f)),sky=lt(K(.005f),cv); F O[3]={K(0),K(0),K(0)},Q[5],si=K(1),Tg=K(1),Te=K(1); if(P->flash>.002f){ F s=K(0); for(int t=0;t<4;t++) s=s+wb[t]*(F)gat((const uint32_t*)sil,id[t]); si=K(1)-K(P->flashsil)*s; }
    float w0=0,w1=0; if(wt&&st_==2&&n==16){ w0=wt[(y>>3)*bw+(x>>3)]; w1=wt[(y>>3)*bw+(x>>3)+1]; } int fi=w0>0||w1>0; float wl[16]; F wv=K(0); if(fi){ for(int q=0;q<16;q++) wl[q]=q<8?w0:w1; wv=ld(wl); } size_t i1=(size_t)y*W+x;
    if(any(geo)){ pick(lo,NN,near_,far_,id,wb,d,Q); if(fi) for(int k=0;k<5;k++) Q[k]=sel(lt(K(0),wv),mix(Q[k],ld(fine+MM*k+i1),wv),Q[k]); F m=sel(geo,K(1)-cv,K(0)); Tg=Q[3]; for(int k=0;k<3;k++) O[k]=O[k]+m*(Q[k]*K(dk)+Q[4]*si*K(fc[k])); }
    if(any(sky)){ pick(lo,NN,near_,far_,id,wb,K(FAR_),Q); if(fi) for(int k=0;k<5;k++) Q[k]=sel(lt(K(0),wv),mix(Q[k],ld(fine+MM*(k+5)+i1),wv),Q[k]); F m=sel(sky,cv,K(0)); Te=Q[3]; for(int k=0;k<3;k++) O[k]=O[k]+m*(Q[k]*K(dk)+Q[4]*si*K(fc[k])); }
    float B[5][16]; for(int k=0;k<3;k++) st(B[k],O[k]); st(B[3],Tg); st(B[4],Te); size_t i0=(size_t)y*W+x; for(int q=0;q<n;q++){ for(int k=0;k<3;k++) air_[(i0+q)*3+k]=B[k][q]; t1[(i0+q)*2]=B[3][q]*dk; t1[(i0+q)*2+1]=B[4][q]*dk; } } }
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t i=(size_t)y*W+x; float a[3],tg=G0[i*2],te=G0[i*2+1]; for(int k=0;k<3;k++) a[k]=air_[i*3+k]; if(x&&y&&x<W-1&&y<H-1){ float d=dg[i],lo_=d*.93f-.3f,hi=d*1.07f+.3f; float e0=dg[i-1],e1=dg[i+1],e2=dg[i-W],e3=dg[i+W]; if(e0<lo_||e0>hi||e1<lo_||e1>hi||e2<lo_||e2>hi||e3<lo_||e3>hi){ float s=0; for(int k=0;k<3;k++) a[k]=0; tg=0; for(int v=-1;v<2;v++)for(int u=-1;u<2;u++){ size_t j=i+v*W+u; float g=(u&&v)?.0625f:(u||v)?.125f:.25f; s+=g; for(int k=0;k<3;k++) a[k]+=g*air_[j*3+k]; tg+=g*G0[j*2]; } } }
    float E=0,G=0; for(int k=0;k<3;k++){ E=env[i*3+k]; G=rgb[i*3+k]-E; G=G<0?0:G; out[i*3+k]=G*tg+E*te+a[k]; } } }
// ================================================================= rain. The drops live in boxes that wrap around the eye: they keep their place in the world when the camera moves. Thin lines, hidden behind everything that is nearer
static inline float wrap(float x,float b){ x=fmodf(x,b); if(x<0) x+=b; return x-b*.5f; }
void rain(const Par*P,const float*lamp,const float*dist,int W,int H,float*img){ if(P->rain<=0&&P->drizzle<=0) return; const float*R=P->R; int nl=(int)P->nl,nt=omp_get_max_threads(); static float*buf; static size_t have; size_t N3=(size_t)W*H*3; if(have<N3*(nt-1)){ free(buf); have=N3*(nt-1); buf=malloc(have*4+64); }
  static const float BOX[5]={13,34,84,190,40},NUM[5]={1100,5200,13000,21000,5200};      // the last one is the drizzle
  #pragma omp parallel num_threads(nt)
  { int me=omp_get_thread_num(); float*out=me?buf+N3*(me-1):img; if(me) memset(out,0,N3*4);
    for(int L=0;L<5;L++){ float am=L==4?P->drizzle:P->rain,B=BOX[L]; int n=(int)(NUM[L]*(L==4?1.f:sqrtf(satf(am)))); if(am<=0) continue; float ks=L==4?1:.45f+.55f*am;
      #pragma omp for schedule(static)
      for(int i=0;i<n;i++){ uint32_t a=hs(i,L,11,5),b=hs(i,L,12,5),c=hs(i,L,13,5),d=hs(i,L,14,5); float h1=hf(d),h2=hf(hs(i,L,15,5)),v[3]={P->rainv[0]*(.8f+.4f*h2),P->rainv[1]*(.8f+.4f*h1),P->rainv[2]*(.82f+.36f*h1)}; float q[3]={hf(a)*B,hf(b)*B,hf(c)*B}; if(L==4){ v[0]=P->rainv[0]*.6f; v[1]=P->rainv[1]*.6f; v[2]=P->rainv[2]*(.10f+.10f*h1); float t=P->T*(1.1f+h2); q[0]+=.5f*sinf(t+6.28f*h1); q[1]+=.5f*cosf(t*.8f+6.28f*h2); q[2]+=.3f*sinf(t*1.3f+9*h2); }
        float r[3]; for(int k=0;k<3;k++) r[k]=wrap(q[k]+v[k]*P->T-P->o[k],B); float ed=maxf(maxf(fabsf(r[0]),fabsf(r[1])),fabsf(r[2]))*2/B; ed=satf((1-ed)*5); if(ed<=0) continue; float wz=P->o[2]+r[2]; if(wz<0) continue; ed*=satf((P->z0+14-wz)*.04f); if(ed<=0) continue;
        float e[3]; for(int k=0;k<3;k++) e[k]=r[k]-(v[k]-P->camv[k])*P->shutter*(L==4?1.f:1.35f); float z0=r[0]*R[6]+r[1]*R[7]+r[2]*R[8],z1=e[0]*R[6]+e[1]*R[7]+e[2]*R[8]; if(z0<.7f||z1<.7f) continue;
        float x0=P->cx+P->f*(r[0]*R[0]+r[1]*R[1]+r[2]*R[2])/z0-.5f,y0=P->cy-P->f*(r[0]*R[3]+r[1]*R[4]+r[2]*R[5])/z0-.5f,x1=P->cx+P->f*(e[0]*R[0]+e[1]*R[1]+e[2]*R[2])/z1-.5f,y1=P->cy-P->f*(e[0]*R[3]+e[1]*R[4]+e[2]*R[5])/z1-.5f; if((x0<-4&&x1<-4)||(x0>W+4&&x1>W+4)||(y0<-4&&y1<-4)||(y0>H+4&&y1>H+4)) continue;
        float ds=sqrtf(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]),w=P->f*(L==4?.020f:.013f+.008f*h2)/z0,fat=maxf(w,1.05f); if(L==0) fat=maxf(w,1.6f)+P->f*.010f*satf(1-z0/5); float al=minf(1,w/fat)*ed*ks*satf((z0-.7f)*.8f); if(L==0) al*=.55f;
        // light on the drop: the night, and every lamp (strongest when the lamp is behind the drop)
        float col[3]={P->rainc[0],P->rainc[1],P->rainc[2]}; for(int l=0;l<nl;l++){ const float*m=lamp+l*16; float g[3]={P->o[0]+r[0]-m[0],P->o[1]+r[1]-m[1],P->o[2]+r[2]-m[2]},g2=g[0]*g[0]+g[1]*g[1]+g[2]*g[2],rr=m[6]*1.2f; if(g2>rr*rr) continue; float ig=1/sqrtf(g2+1e-3f),co=(g[0]*m[9]+g[1]*m[10]+g[2]*m[11])*ig,cn=satf((co-m[7])/maxf(m[8]-m[7],1e-3f)); cn=cn*cn*(3-2*cn); cn=cn+(1-cn)*m[12]; float fw=-(g[0]*r[0]+g[1]*r[1]+g[2]*r[2])*ig/(ds+1e-3f),wi=1-g2/(rr*rr); float I_=30.f*cn*wi*wi/(g2+2.5f)*(.35f+1.3f*powf(.5f+.5f*fw,4)); for(int k=0;k<3;k++) col[k]+=m[3+k]*I_; }
        float fg=expf(-minf(ds*P->fog*.6f*expf(-maxf(wz-P->fogz,0)/P->fogh),6)),kk=al*P->raink*fg; for(int k=0;k<3;k++) col[k]*=kk; if(col[0]+col[1]+col[2]<8e-4f) continue;
        // a soft line
        float dx=x1-x0,dy=y1-y0,len=sqrtf(dx*dx+dy*dy); if(len>900) continue; int nx=fabsf(dx)>fabsf(dy); float am0=nx?x0:y0,am1=nx?x1:y1; if(am0>am1){ float t=am0; am0=am1; am1=t; } int lim=nx?W:H,s0=(int)floorf(am0-.5f),s1=(int)ceilf(am1+.5f); s0=s0<0?0:s0; s1=s1>lim-1?lim-1:s1; float sl=nx?(fabsf(dx)>1e-3f?dy/dx:0):(fabsf(dy)>1e-3f?dx/dy:0),bA=nx?x0:y0,bB=nx?y0:x0,wd=fat*.5f*sqrtf(1+sl*sl),span=maxf(am1-am0,1e-3f);
        for(int s=s0;s<=s1;s++){ float u=satf((s-am0)/span),en=minf(1,minf(s-am0+1,am1-s+1)); if(en<=0) continue; float pr=len>3?en*minf(1,4*u*(1-u)+.12f):en; float cc=bB+sl*(s-bA); int c0=(int)ceilf(cc-wd-.5f),c1=(int)floorf(cc+wd+.5f); int l2=nx?H:W; c0=c0<0?0:c0; c1=c1>l2-1?l2-1:c1; for(int t=c0;t<=c1;t++){ float cv=satf(wd+.5f-fabsf(t-cc)); if(cv<=0) continue; size_t p=nx?(size_t)t*W+s:(size_t)s*W+t; if(dist[p]<ds) continue; cv*=pr; out[p*3]+=col[0]*cv; out[p*3+1]+=col[1]*cv; out[p*3+2]+=col[2]*cv; } } } }
    #pragma omp barrier
    #pragma omp for schedule(static)
    for(int y=0;y<H;y++) for(int t=1;t<nt;t++){ const float*b=buf+N3*(t-1)+(size_t)y*W*3; float*o=img+(size_t)y*W*3; for(int i=0;i<W*3;i++) o[i]+=b[i]; } } }
// ================================================================= colours: Blender's own table (filled by air.py from OpenColorIO), glow, dark corners, grain -> 8 bit blue green red
enum{LN=65}; static float LT[LN*LN*LN*4+16]; static float Llo=-11.f,Lhi=7.f;
void lut_nodes(float*o){ for(int i=0;i<LN;i++) o[i]=exp2f(Llo+(Lhi-Llo)*i/(LN-1))-exp2f(Llo); }
void lut_set(const float*t){ for(int i=0;i<LN*LN*LN;i++){ for(int k=0;k<3;k++) LT[i*4+k]=t[i*3+k]; LT[i*4+3]=0; } }
// glow = quarter size picture that is mixed in
void finish(const float*lin,int W,int H,const float*glow,int gw,int gh,float gk,float vig,float grain,int frame,float gain,unsigned char*out){ float e0=exp2f(Llo),sc=(LN-1)/(Lhi-Llo);
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++) for(int x=0;x<W;x+=16){ int n=W-x<16?W-x:16; float B[3][16]; for(int q=0;q<16;q++){ const float*p=lin+((size_t)y*W+x+(q<n?q:n-1))*3; for(int k=0;k<3;k++) B[k][q]=p[k]; } F c[3]={ld(B[0]),ld(B[1]),ld(B[2])};
    if(gk>0){ float v=(y+.5f)*gh/H-.5f; int y0=(int)floorf(v),y1=y0+1; float fy=v-y0; y0=y0<0?0:y0; y1=y1>gh-1?gh-1:y1; float G[3][16]; for(int q=0;q<16;q++){ float u=(x+q+.5f)*gw/W-.5f; int a=(int)floorf(u),b=a+1; float fx=u-a; a=a<0?0:a>gw-1?gw-1:a; b=b>gw-1?gw-1:b; for(int k=0;k<3;k++) G[k][q]=(glow[((size_t)y0*gw+a)*3+k]*(1-fx)+glow[((size_t)y0*gw+b)*3+k]*fx)*(1-fy)+(glow[((size_t)y1*gw+a)*3+k]*(1-fx)+glow[((size_t)y1*gw+b)*3+k]*fx)*fy; } for(int k=0;k<3;k++) c[k]=c[k]*K(1-gk)+ld(G[k])*K(gk); }
    float X[16]; for(int q=0;q<16;q++) X[q]=(x+q+.5f)/W*2-1; float vy=(y+.5f)/H*2-1; F vx=ld(X),r2=vx*vx*K(.55f)+K(vy*vy*.55f),vg=K(gain)/(K(1)+r2*K(vig)); F u[3]; for(int k=0;k<3;k++) u[k]=clamp((vlog2(vmax(c[k]*vg,K(0))+K(e0))-K(Llo))*K(sc),0,LN-1.001f);
    F f[3]; I i[3]; for(int k=0;k<3;k++){ F a=vflo(u[k]); f[k]=u[k]-a; i[k]=vint(a); } I b=ishc(iadd(imul(iadd(imul(i[0],KI(LN)),i[1]),KI(LN)),i[2]),2); F O[3]={K(0),K(0),K(0)}; F ia=K(1)-f[0],ib=K(1)-f[1],ic=K(1)-f[2]; for(int t=0;t<8;t++){ F w=((t&4)?f[0]:ia)*((t&2)?f[1]:ib)*((t&1)?f[2]:ic); I q=iadd(b,KI((((t>>2)*LN+((t>>1)&1))*LN+(t&1))*4)); for(int k=0;k<3;k++) O[k]=O[k]+w*(F)gat((const uint32_t*)LT,iadd(q,KI(k))); }
    if(grain>0){ float R[16]; for(int q=0;q<16;q++){ uint32_t z=hs(x+q,y,frame,77); R[q]=((z&1023)+((z>>10)&1023)+((z>>20)&1023))*(1.f/1023.f)-1.5f; } F lu=O[0]*K(.3f)+O[1]*K(.6f)+O[2]*K(.1f),g=ld(R)*K(2.f*grain/255.f)*(K(.45f)+K(2.2f)*lu*(K(1)-lu)); for(int k=0;k<3;k++) O[k]=O[k]+g; }
    // a tiny ordered shake before rounding, so that smooth fog shows no steps
    float D[16]; for(int q=0;q<16;q++) D[q]=BN[((y+frame*13)&63)*64+((x+q+frame*29)&63)]; F dt=ld(D); int o[3][16]; for(int k=0;k<3;k++){ I v=vint(clamp(O[k]*K(255.f)+dt,0,255.f)); memcpy(o[k],&v,64); } unsigned char*p=out+((size_t)y*W+x)*3; for(int q=0;q<n;q++){ p[q*3]=o[2][q]; p[q*3+1]=o[1][q]; p[q*3+2]=o[0][q]; } } }
