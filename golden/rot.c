// Three ways to write a rotation in B bits. Errors are arcs on the quaternion sphere (half the turn), as in arXiv 2610.22052.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
typedef double D; static D G[60][4],F[6][3]; static uint64_t s=88172645463325252ull;
static inline uint64_t rn(){s^=s<<13;s^=s>>7;s^=s<<17;return s*2685821657736338717ull;} static inline D u(){return (rn()>>11)*0x1p-53;}
static void rq(D*q){D n;do{n=0;for(int i=0;i<4;i++){q[i]=2*u()-1;n+=q[i]*q[i];}}while(n>1||n<1e-4);n=1/sqrt(n);for(int i=0;i<4;i++)q[i]*=n;}
static inline void mul(const D*a,const D*b,D*c){c[0]=a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3];c[1]=a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2];c[2]=a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1];c[3]=a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0];}
static void norm(D*q){D n=0;for(int i=0;i<4;i++)n+=q[i]*q[i];n=1/sqrt(n);for(int i=0;i<4;i++)q[i]*=n;}
static D err(const D*a,const D*b){D m=0,p=0;for(int i=0;i<4;i++){m+=(a[i]-b[i])*(a[i]-b[i]);p+=(a[i]+b[i])*(a[i]+b[i]);}return 2*asin(sqrt(m<p?m:p)/2);}
// smallest three and max-norm with the cubic warp, n steps an axis, 4 n^3 codes
static void s3(const D*q,int n,D*o){int k=0;for(int i=1;i<4;i++)if(fabs(q[i])>fabs(q[k]))k=i;D sg=q[k]<0?-1:1,h=0;for(int i=0;i<4;i++)if(i!=k){D x=sg*q[i]*M_SQRT2;int c=(int)floor((x+1)/2*n);if(c<0)c=0;if(c>=n)c=n-1;o[i]=((c+.5)/n*2-1)/M_SQRT2;h+=o[i]*o[i];}o[k]=sqrt(h<1?1-h:0);norm(o);}
static D W=.373964;static void mx(const D*q,int n,D*o){int k=0;for(int i=1;i<4;i++)if(fabs(q[i])>fabs(q[k]))k=i;for(int i=0;i<4;i++)if(i!=k){D y=q[i]/q[k],x=y;for(int j=0;j<6;j++)x-=(W*x*x*x+(1-W)*x-y)/(3*W*x*x+1-W);int c=(int)floor((x+1)/2*n);if(c<0)c=0;if(c>=n)c=n-1;x=(c+.5)/n*2-1;o[i]=W*x*x*x+(1-W)*x;}o[k]=1;norm(o);}
// golden: 60 turns x a body-centred lattice in a dodecahedron, in angle coordinates
static D dl,RI=M_PI/10; // lattice: dl*(2Z^3 or 2Z^3+1)
static inline int in(int x,int y,int z){ // does the lattice cell of this point reach into the dodecahedron?
 for(int f=0;f<6;f++){D a=fabs(F[f][0]),b=fabs(F[f][1]),c=fabs(F[f][2]);D m=fmax(a,fmax(b,c)),l=fmin(a,fmin(b,c)),md=a+b+c-m-l;
  // support of the truncated octahedron with corners at permutations of (0,.5,1): m*1+md*.5
  if(fabs(x*F[f][0]+y*F[f][1]+z*F[f][2])*dl>RI+dl*(m+.5*md)+1e-12)return 0;}return 1;}
static int64_t count(int M){int64_t n=0;for(int z=-M;z<=M;z++)for(int y=-M;y<=M;y++)if(!((y^z)&1))for(int x=-M;x<=M;x++)if(!((x^z)&1))n+=in(x,y,z);return n;}
static void gd(const D*q,D*o){int k=0;D b=-1;for(int i=0;i<60;i++){D d=fabs(G[i][0]*q[0]+G[i][1]*q[1]+G[i][2]*q[2]+G[i][3]*q[3]);if(d>b){b=d;k=i;}}
 D c[4]={G[k][0],-G[k][1],-G[k][2],-G[k][3]},r[4];mul(c,q,r);if(r[0]<0)for(int i=0;i<4;i++)r[i]=-r[i];D v=sqrt(r[1]*r[1]+r[2]*r[2]+r[3]*r[3]),g=v>1e-15?atan2(v,r[0])/v:1;D t[3]={r[1]*g/dl,r[2]*g/dl,r[3]*g/dl};
 D p[3],e[3],dp=0,de=0;for(int i=0;i<3;i++){p[i]=2*rint(t[i]/2);e[i]=2*rint((t[i]-1)/2)+1;dp+=(t[i]-p[i])*(t[i]-p[i]);de+=(t[i]-e[i])*(t[i]-e[i]);}D*w=dp<de?p:e;
 if(!in(w[0],w[1],w[2])){printf("OUTSIDE\n");exit(1);}
 D a=sqrt(w[0]*w[0]+w[1]*w[1]+w[2]*w[2])*dl,h=a>1e-15?sin(a)/a*dl:dl;D x[4]={cos(a),w[0]*h,w[1]*h,w[2]*h};mul(G[k],x,o);}
int main(int ac,char**av){int B=atoi(av[1]);long N=atol(av[2]);FILE*f=fopen("G.txt","r");for(int i=0;i<60;i++)for(int j=0;j<4;j++)if(fscanf(f,"%lf",&G[i][j])!=1)return 1;for(int i=0;i<6;i++)for(int j=0;j<3;j++)if(fscanf(f,"%lf",&F[i][j])!=1)return 1;
 D cap=ldexp(1,B);int n=(int)floor(cbrt(cap/4)+1e-9);
 // finest lattice that fits: bisect on the spacing
 D lo=1e-6,hi=.3;lo=cbrt(60*.172/4/cap)*.9;hi=lo*2.5;int64_t c=0;for(int i=0;i<(B>26?14:40);i++){dl=(lo+hi)/2;c=count((int)(.40/dl)+3);if(60.*c<=cap)hi=dl;else lo=dl;}dl=hi;c=count((int)(.40/dl)+3);
 D m[3]={0},a[3]={0};for(long i=0;i<N;i++){D q[4],o[4];rq(q);s3(q,n,o);D e=err(q,o);a[0]+=e;if(e>m[0])m[0]=e;mx(q,n,o);e=err(q,o);a[1]+=e;if(e>m[1])m[1]=e;gd(q,o);e=err(q,o);a[2]+=e;if(e>m[2])m[2]=e;}
 // sharpen the maxima by climbing from many starts
 for(int w=0;w<3;w++)for(int st=0;st<3000;st++){D q[4],o[4],b=-1;for(int i=0;i<200;i++){D t[4];rq(t);w==0?s3(t,n,o):w==1?mx(t,n,o):gd(t,o);D e=err(t,o);if(e>b){b=e;memcpy(q,t,sizeof t);}}D h=b/2;for(int i=0;i<300;i++){D t[4],r[4];rq(r);for(int j=0;j<4;j++)t[j]=q[j]+h*r[j];norm(t);w==0?s3(t,n,o):w==1?mx(t,n,o):gd(t,o);D e=err(t,o);if(e>b){b=e;memcpy(q,t,sizeof t);}else h*=.97;}if(b>m[w])m[w]=b;}
 D k=180/M_PI;printf("%d bits | smallest three max %.5f mean %.5f | max-norm+warp max %.5f mean %.5f | golden max %.5f mean %.5f (codes used %.1f%%, lattice radius %.5f)\n",B,m[0]*k,a[0]/N*k,m[1]*k,a[1]/N*k,m[2]*k,a[2]/N*k,100*60.*c/cap,dl*sqrt(5)/2*k);}
