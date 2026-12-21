// Original C++17 shot kit. The host owns all file access. RGB values are display-referred.
using byte=unsigned char;
struct Pix { byte r,g,b; };
struct RGBA {byte r,g,b,a;};
constexpr int W=1280,H=720,A=640,B=240;
Pix src[H][W],dst[H][W];
RGBA atlas[21][B][A];
extern "C" int input(){return (int)src;}
extern "C" int output(){return (int)dst;}
extern "C" int texture(){return (int)atlas;}
float lo(float a,float b){return a<b?a:b;}
float hi(float a,float b){return a>b?a:b;}
float absf(float x){return __builtin_fabsf(x);}
float sat(float x){return lo(1,hi(0,x));}
float sq(float x){return x*x;}
float root(float x){return __builtin_sqrtf(hi(0,x));}
float G(float a){float v=hi(0,1-sq(a)*.0625f);v*=v;v*=v;return sq(sq(v));}
float S(float x){x=sat(x);return x*x*(3-2*x);}
float lerp(float a,float b,float w){return a+(b-a)*w;}
float ramp(float x,float a,float b){return S((x-a)/(b-a));}
float cycle(float a){a-=__builtin_floorf(a);return 1-2*S(absf(a-.5f)*2);}
struct C{
 float r,g,b;
 C(float x,float y,float z):r(x),g(y),b(z){}
 C(Pix p):r(p.r),g(p.g),b(p.b){}
 C operator+(C c)const{return {r+c.r,g+c.g,b+c.b};}
 C operator-(C c)const{return {r-c.r,g-c.g,b-c.b};}
 C operator*(float k)const{return {r*k,g*k,b*k};}
 float l()const{return .25f*r+.59f*g+.16f*b;}
 Pix pack()const{return {byte(lo(255,hi(0,r+.5f))),byte(lo(255,hi(0,g+.5f))),byte(lo(255,hi(0,b+.5f)))};}
};
C mix(C a,C b,float p){return a+(b-a)*sat(p);}

// All coordinates use the decoded frame. Gate and scenery are sample geometry.
// Replace these functions for a different shot. Disable them on real plates unless measured.
float hash(int i){
 unsigned v=unsigned(i)*2654435761u;
 return ((v^(v>>13))&1023)/1023.f;
}
float opening(float x,float t){
 return ramp(700*ramp(t,.31f,.69f)-absf(x-640),0,3);
}
C skyline(C c,float x,float y,float travel,int layer){
 float inv=1-travel*(.12f+.10f*layer);
 float u=(x-640)*inv+640, v=(y-385)*inv+385;
 float span=16+layer*11;
 int i=int(u/span);float a=u-i*span;
 float roof=509+layer*23-hash(i+layer*57)*(60+layer*17);
 float strength=ramp(v,roof,roof+2)*ramp(v,644,547)*ramp(absf(u-640),580,305);
 float lit=ramp(absf(a-span*.46f),span*.36f,span*.31f)*
           ramp(absf(v-roof-10*int((v-roof)/10)-4),2.4f,.6f);
 C block=C(6,49,73)+C(111,103,61)*(lit*(.32f+.68f*hash(7*i)));
 return mix(c,block,strength*(.24f+layer*.19f));
}
C rough(float x,float y,float t,float u,float v){
 C sea=mix(C(14,121,145),C(2,25,44),y/H);
 sea=skyline(skyline(sea,x,y,t,0),x,y,t,1);
 float body=ramp(sq(u/1.64f)+sq((v-.36f)/.41f),1.03f,.97f);
 sea=mix(sea,C(22,60,77)+C(22,65,77)*G(v/.26f),body);
 sea=mix(sea,C(132,240,230),ramp(sq(u+1.21f)+sq(v-.31f),.002f,.0006f));
 float gap=700*ramp(t,.31f,.69f);
 float d=absf(x-640)-gap;
 C door=C(14,39,51)+C(23,47,53)*G(d/181)+C(197,107,26)*G((d-7)/4);
 float ring=root(sq(d)+sq(y-360));
 door=door+C(19,124,131)*G((ring-275)/7)+C(171,95,46)*G((ring-74)/5);
 return mix(door,sea,opening(x,t));
}
// Sample premultiplied colors, including at transparent edges.
struct Ink{ C c;float a; };
Ink sample(int k,float x,float y){
 int i=int(x),j=int(y);
 float a=x-i,b=y-j,alpha=0;C c(0,0,0);
 for(int v=0;v<2;v++)for(int u=0;u<2;u++){
  RGBA p=atlas[k][j+v][i+u];
  float w=(u?a:1-a)*(v?b:1-b)*p.a/255.f;
  c=c+C(p.r,p.g,p.b)*w;alpha+=w;
 }
 return {c,alpha};
}
// Cupped pad and broad flexible load straps. Curve toward a central brace
// which stops above the fin. Cylindrical light falloff on the edges and buckles.
C yoke(C p,float a,float b,float unit,float view){
 float soft=1.37f/unit;
 float shift=.0039f*(14-view);
 float s=a-shift;
 float side=s>0?1:-1;
 float h=.217f+.018f*side;
 float t=sat((b-.03f)/(h-.03f));
 float centre=side*(.39f-.103f*t*t)+.044f*t;
 float d=s-centre, r=absf(d);
 float w=.052f+.081f*sq(1-t)+.014f*t;

 float bed=.053f+.048f*G((absf(s)-.39f)/.135f)-.053f*sq(s/.625f);
 float base=hi(absf(s)-.619f,b-bed);
 float buckle=absf(b-h+.031f+.25f*d*side);
 float belt=hi(r-w,b-h+.24f*d*side+.034f*sq(d/.088f));
 float cable=b-(.11f+.067f*sq((s-.03f)/.33f)+.057f*s);
 float bridge=hi(absf(s-.03f)-.32f,absf(cable)-.016f);
 float dist=lo(lo(base,belt),bridge);
 float shadow=G((dist-.011f)/.034f)*.47f;
 p=p*(1-shadow)+C(0,4,6)*shadow;
 if(dist>soft)return p;
 C ink(5,29,44),chamfer(65,104,118);
 C val=ink+C(52,78,82)*G((b-bed+.013f)/.008f);
 val=mix(val,ink+C(41,65,70)*G((cable+.006f)/.007f),ramp(bridge,soft,-soft));
 float lambert=.57f+.28f*cycle(b*1.85f-.06f)-1.9f*d;
 C band=ink+chamfer*(.51f*lambert);
 band=band+C(75,81,73)*(G((r-w+.014f)/.007f)*lambert);
 band=mix(band,C(176,138,68)*lambert,ramp(absf(d+.01f*side),.018f,.008f));
 band=mix(band,ink+chamfer*(.9f*lambert),ramp(buckle,.032f,.019f));
 band=band+C(22,102,111)*(G(buckle/.008f)*ramp(r,.044f,.027f));
 band=band+C(46,67,65)*G((buckle-.022f)/.005f);
 val=mix(val,band,ramp(belt,soft,-soft));
 val=val+C(4,13,16);
 return mix(p,val,ramp(dist,soft,-soft));
}

C attach(C p,float u,float v,float view,float haze,float size){
 if(v>=0 && v<.37f){
  C pad=yoke(p,u,v,size,view);
  p=mix(p,pad,ramp(v,0,.018f)*ramp(.35f-v,0,.06f)*ramp(.69f-absf(u),0,.05f));
 }
 // Relative to the mount. Transparent canvas pivot at (320,177).
 float x=320+u*400,y=177+v*400;
 if(x<0||x>=A-1||y<0||y>=B-1)return p;
 int i=int(lo(view,19));float w=view-i;
 Ink a=sample(i,x,y),b=sample(i+1,x,y);
 float alpha=lerp(a.a,b.a,w);
 C c=mix(a.c,b.c,w);
 float contact=G((v-.041f)/.078f)*ramp(absf(u),.64f,.45f);
 p=p*(1-.53f*contact);
 C lit=C(c.r*.83f,c.g*.96f,c.b);
 lit=mix(lit,C(4,79,99)*alpha,haze);
 return p*(1-alpha)+lit;
}
// mode 0 = blocking, 1 = example finish, 2 = real footage with an insert.
extern "C" void render(int mode,float t,float cx,float cy,float size,float cs,float sn,
                       float view,float haze,float opacity,float left,float right){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float dx=x-cx,dy=y-cy;
  float u=(dx*cs+dy*sn)/size,v=(dy*cs-dx*sn)/size;
  C p=mode==2?C(src[y][x]):rough(x,y,t,u,v);
  if(mode && absf(u)<.81f && absf(v)<.47f){
   float mask=mode==2?ramp(x-left,0,3)*ramp(right-x,0,3):opening(x,t);
   p=mix(p,attach(p,u,v,view,haze,size),mask*opacity);
  }
  dst[y][x]=p.pack();
 }
}
