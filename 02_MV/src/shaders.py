vert="""#version 430
in vec3 pos,normal,pigment;
in float light,bone,fx;
in vec2 uv;
uniform mat4 vp,model,rig[110];
uniform float t,energy,rush,bass,motion;
uniform vec3 cam;
uniform float keyboard[110], echoKeys[110], trails[110];
uniform float alternate,identity,refidentity,flux,exitstage,orbs,swirl;
out vec3 world,norm,base;
out float emi;
out vec2 st;
flat out int kind,mirror;
uniform int reflectOnly;
float hash(float p){return fract(sin(p*43.214)*12561.351);}
void main(){
 int b=int(bone+.1);kind=int(fx+.1);mirror=gl_InstanceID+reflectOnly;
 mat4 T=model*rig[b]; vec3 p=pos;
 st=uv;emi=light;base=pigment;
 vec3 N=normal;
 float ident=mirror==1?refidentity:identity;
 float value=mirror==1 && alternate>.5 ? echoKeys[b]:keyboard[b];
 if(kind==5){
    p.y-=value*.023*smoothstep(.441,.719,p.z);
    emi+=value*1.4;
 }
 if(kind==33){
    p.x+=sin((p.z+.04)*23.)*sin(t*66.+float(b))*.0024*value;
    emi+=value*1.88;
 }
 if(kind==34)p.y+=.033*value;
 if(kind==36){
    float a=p.y;
    float k=trails[b];
    float w=p.z*(.0008+.0032*value+.00086*energy)*k;
    float h=sin(a*3.14159265);
    float key=float(b-54)/39.;
    p=vec3(p.x*(1.-2.*smoothstep(.0,1.,a))+h*.041*cos(6.*a+t*1.71+key*3.)+w,
           .753+h*(.59+key*.56+.06*sin(t*3.+key*6.))+w*.71,
           .693+a*(2.*orbs-1.386));
    emi=(.31+2.61*pow(max(0.,cos(6.283*(a-t*1.05)+key*3.)),12.))*k*flux;
    if(k<.012 || flux<.008)p=vec3(0);
 }
 if(kind==5||kind>=30){
    st=vec2(ident,value);
    if(kind==5)emi+=exitstage*value*.68;
 }
 if(kind==37){
    float u=fract(normal.x+t*(.46+.28*normal.y));
    float age=u*(.95+.57*normal.y);
    float k=trails[b];
    float key=(float(b)-64.)*.01632;
    float size=(.003+.006*normal.z)*(.26+k*.86);
    vec3 ctr=vec3(key+age*age*(normal.y-.5)*1.19,.74+age*(.88+.64*normal.z+exitstage*1.37),.698+age*age*.69);
    p=ctr+vec3(size*pos.x,size*pos.y*(1.46+exitstage*3.7),size*pos.x*(normal.x-.5)*1.5);
    emi=flux*(.55+k*2.9)*smoothstep(.01,.08,u)*(1.-smoothstep(.39,.98,u))*(.16+.84*k+exitstage*.49);
    N=vec3(0,0,1);
 }
 if(kind==15){
    float dt=t*1.05-(t>60.?80.:32.);
    vec3 center=normal;
    center.y=dt*(2.3+st.x*7.)-.95*dt*dt-st.y*5.;
    center.xz*=.45+.16*dt;
    p*=vec3(.28,.63+1.54*st.x,.44)*(1.-smoothstep(1.5,3.2,dt));
    p+=center;
    N=vec3(.23,.65,.9);
    base=mix(vec3(.25,.76,1.),vec3(.86,.96,1.),st.x);
 }
 if(kind==8 || kind==9){
    vec3 center=normal;
    float a=st.x;float ph=st.y;
    float f=t*(.25+ph*1.9)+a*32.;
    vec2 cs=vec2(cos(f),sin(f));
    mat2 rot=mat2(cs.x,cs.y,-cs.y,cs.x);
    p.xy=rot*p.xy;p.yz=rot*p.yz;
    if(kind==8){
      center.y=mod(center.y+t*(.26+a*.5)+rush*(.6+ph),15.)-2.;
      center.x+=sin(t*.75+a*82.)*.79;
      center.z+=sin(t*.67+a*8.)*1.13;
      p*=.5+energy;
      N=vec3(cs.x*cs.y,cs.y*cs.y,cs.x);
      emi*=.12+1.8*pow(abs(cs.x),20.)+.26*bass;
    }else{
      center.y=mod(center.y+t*(.12+a*.29)+rush*(.24+ph*.35),14.)-.3;
      center.x+=.31*sin(a*53.+t*1.13);
      p*=.55+energy*.4;N=vec3(0,0,1);emi*=.6+.39*cos(3.*f);
    }
    p+=center;
 }
 if(kind==10){
    p.y+=.033*sin(t*7.+p.z);
 }
 if(kind==11){ // white wings
    float a=1.31*sin(t*14.+st.x*35.);
    p.xy=mat2(cos(a),-sign(p.x)*sin(a),sign(p.x)*sin(a),cos(a))*p.xy;
    p+=normal+vec3(sin(t*1.63+st.x*62.)*.32,mod(normal.y+t*(.24+.38*st.x),6.)-normal.y,cos(t*1.17+st.y*37.)*.44);
    N=vec3(0,0,1);
 }
 world=(T*vec4(p,1)).xyz;norm=mat3(T)*N;
 
 if(mirror==1){world.y=-world.y;norm.y=-norm.y;}
 gl_Position=vp*vec4(world,1);
}
"""
frag="""#version 430
in vec3 world,norm,base;
in float emi;
in vec2 st;
flat in int kind,mirror;
uniform float t,bass,energy,lightlevel,fog,prism;
uniform vec3 cam,tint,accent;
uniform int category;
uniform sampler2D noiseTex;
out vec4 color;
const float PI=3.14159265359;
float sat(float x){return clamp(x,0.,1.);}
float wire(float x,float w){return smoothstep(0.,max(.001,fwidth(x)),abs(x)-w);}
vec3 palette(float k){
 vec3 r=mix(tint,accent,smoothstep(.15,.95,fract(k)));
 return mix(r,.55+.45*cos(vec3(.0,4.15,2.08)+6.28*k+t*.72),prism);
}
vec3 rose(vec2 p){
 float r=length(p);if(r>1.)discard;
 float a=atan(p.y,p.x); float f=a*1.90986;
 float k=floor(f+.5);
 float l=fract(f+.5)-.5;
 float w=l*.52359878;
 vec2 q=vec2(cos(w),sin(w))*r;
 float d=length((q-vec2(.537,0))*vec2(1.,2.9));
 float d2=length(q-vec2(.715,0));
 float d3=length(q-vec2(.326,0));
 float petal=.13+.65*abs(cos(6.*a));
 float cell=floor(18.*r)+k*7.+step(0.,l);
 vec3 c=palette(.12*cell+.41*sin(cell*17.))*.54;
 if(d<.354)c=palette(.31+.014*k+.1*sign(l))*(1.+.26*cos(d*37.));
 if(d2<.087||d3<.063)c=vec3(1,.72,.32)*1.26;
 if(d>.351 && r<.878)c=palette(.98+.065*k)*.38;
 float borders=wire(d-.357,.009)*wire(d2-.087,.005)*wire(d3-.064,.006)*wire(q.y,.004);
 if(r>.84){
  c=palette(.22*floor(f*6.)+r);
  borders=wire(fract(f*6.+.5)-.5,.036)*wire(r-.86,.006)*wire(r-.952,.005);
  if(r>.963)c=vec3(1,.725,.39);
 }
 if(r<.203){
   borders=wire(r-.186,.01)*wire(r-.102,.006)*wire(cos(a*6.),.07);
   c=mix(accent,vec3(1,.92,.69),sat(1.35-r*7.));
 }
 if(abs(r-.836)<.013||abs(r-.217)<.008)c=vec3(1,.71,.29);
 if(r<.067) return vec3(2.6,1.69,.88);
 float grid=wire(fract((r+.12*l)*12.+.5)-.5,.019);
 return (.55+texture(noiseTex,p*1.17).r*.72)*mix(vec3(.006),c,borders*grid);
}
void main(){
 vec3 diff=world-cam;float D=length(diff);vec3 v=-diff/max(.001,D);
 vec3 n=normalize(norm+vec3(.000001)); if(dot(v,n)<0)n=-n;
 vec3 b=base;float e=emi;
 if(category==1 && D<.49) discard;
 if(category==3 && ((mirror==0 && world.y<0.) || (mirror==1 && world.y>0.))) discard;
 if(kind==36 && emi<.003)discard;
 if(kind==37 && (D<.34||world.y<.02||emi<.075))discard;

 if(kind==15 && (world.y<0. || D<1.9))discard;
 if(kind==1){b=rose(st*2.-1.);e*=.88+.25*bass;}
 if(kind==2){
   float x=abs(st.x-.5)*2.;if(st.y>.88+.12*sqrt(1.-x*x))discard;
   vec2 g=vec2(st.x*3.+st.y*15.,st.x*3.-st.y*15.);
   vec2 l=abs(fract(g+.5)-.5);
   float k=dot(floor(g),vec2(.38,.135));
   b=palette(k)*smoothstep(.022,.065,min(l.x,l.y))*(.20+.64*st.y);
   if(x>.84)b=accent*.6;
   if(x>.955||abs(x-.85)<.016)b=vec3(.01);
   if(st.y>.55 && st.y<.706){vec2 q=vec2(st.x-.5,(st.y-.627)*6.8); if(length(q)<.452)b=rose(q/.452);}
 }
 float rim=pow(1.-sat(dot(v,n)),3.);
 vec3 key=normalize(vec3(-.52,.721,.64));
 float nl=dot(n,key);
 vec3 c=b*(.11+.48*max(0.,nl)+.20*smoothstep(-.24,-.21,nl))*vec3(.86,.9,1.04);
 c+=tint*(rim*.38+.21*max(0.,dot(n,vec3(.61,.57,-.53))))*(.21+.81*b);
 c+=accent*.19*max(0.,dot(n,vec3(.83,-.36,-.5)))*(.21+b);
 c+=vec3(1.,.77,.52)*pow(max(dot(reflect(-v,n),key),0.),38.)*(.11+b*.4);
 c+=e*b*lightlevel;
 if(kind==8)c+=rim*tint*.75+vec3(.3,.8,1.)*pow(max(0.,dot(v,n)),12.);
 if(kind==9||kind==11)c=b*e;
 if(kind==2||kind==1)c=b*e*lightlevel;
 if(category==1){
   c*=.22+.35*smoothstep(.0,6.,abs(world.y));
   if(kind==1)c*=2.17;
   if(kind==2)c*=.43;
   if(e>3.)c*=3.;
 }
 if(category==2)c*=.236*smoothstep(.15,2.6,D);
 if(category==3 && kind!=5)c*=.51;
 if(category==3 && kind==5)c*=.62+emi*.31;
 if(category==4)c*=.55;
 if(category==6)c*=.49;
 if(category==0)c*=.77;
 if(kind==5 || kind>=30){
   float who=st.x;
   vec3 note=mix(vec3(1.,.32,.047),vec3(.035,.66,1.),who);
   vec3 metal=mix(vec3(.99,.58,.187),vec3(.648,.837,.965),who);
   vec3 rr=reflect(-v,n);
   float a=atan(rr.x,rr.z);
   float bar=pow(abs(sin(9.*a)),25.)*.58+pow(abs(sin(19.*a+.3)),48.)*.43;
   float lightstrip=pow(abs(sin(a*3.+.82)),9.)*smoothstep(-.34,.11,rr.y);
   float fres=.086+.90*pow(1.-max(0.,dot(v,n)),3.);
   float gloss=pow(max(0.,dot(rr,normalize(vec3(.45,.78,.53)))),45.);
   vec3 env=mix(tint,accent,.5+.45*cos(5.*a))*(bar+.25*lightstrip)+vec3(1.,.84,.63)*(.105+.4*lightstrip+gloss);
   float dark=smoothstep(.02,.44,abs(world.y));
   vec2 spot=world.xz+vec2(.51,-.32)*abs(world.y)+vec2(.09*sin(.52*t),.08*cos(.35*t));
   float sunbeam=.5+.5*sin(6.*spot.x+3.4*spot.y+1.67*cos(3.6*spot.y));
   float caustic=pow(sunbeam,5.)*(.36+.64*pow(cos(6.81*spot.y-spot.x),2.));
   if(kind==30 || kind==34){
      vec3 lacquer=mix(vec3(.014,.013,.022),vec3(.92,.914,.836),who);
      c=lacquer*(.137+.39*max(0.,nl)+.126*(.46+rr.y))+fres*env*.81+.02*tint;
      c+=lacquer*vec3(.09,.13,.21)*sunbeam;
      c+=mix(vec3(.082,.037,.013),vec3(.16,.22,.3),who)*caustic*(.47+abs(n.y));
      c+=vec3(.04,.093,.18)*rim*(.6+sunbeam);
      c*=.63+.37*smoothstep(.082,.86,abs(world.y));
      if(kind==34)c*=.24;
   }
   if(kind==38){
      c=mix(vec3(.95,.54,.154)*(.21+.58*bar+.17*rim+.28*e),vec3(.021,.082,.135)*(1.08+bar),who)+gloss*metal;
   }
   if(kind==31||kind==35){
      c=metal*(.09+.34*abs(nl)+.53*bar+.15*lightstrip+gloss*1.81+.4*e)*(.74+.32*rim);
      if(kind==35)c*=vec3(.31,.38,.55);
   }
   if(kind==32)c=vec3(.118,.041,.013)*(.66+.24*sin(world.z*105.))+.03*env;
   if(kind==33)c=metal*.39+note*(e-.09)*1.52+fres*env;
   if(kind==5){
      c=b*b*(.234+.265*max(nl,0.)+.16*caustic)+.106*env+gloss*.16+note*(st.y*2.69+max(0.,emi-1.61)*1.4);
   }
   if(kind==36 || kind==37)c=note*emi*1.24;
   c*=(.34+.66*dark)*(.76+.21*lightlevel);
   if(kind!=37 && kind!=36 && abs(world.y)<.07) c+=vec3(.18,.275,.465)*exp(-abs(world.y)*74.);
 }
 if(kind==11)c=base*(.76+.48*energy);
 float haze=exp(-pow(D*fog,1.6));
 c=mix((tint*.11+vec3(.012,.009,.024))*(.52+.32*energy),c,haze);
 if(mirror==1)c*=category==3?.811:.33;
 color=vec4(c,(mirror==1?-1.:1.)*(D+1.));
}
"""
quad="""#version 430
out vec2 uv;
void main(){vec2 s=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=s;gl_Position=vec4(s*2.-1.,0.,1.);}
"""
compose="""#version 430
in vec2 uv;
out vec4 color;
uniform sampler2D img,noiseTex;
uniform vec3 cam,tint,accent;
uniform int category;
uniform mat3 basis;
uniform float aspect,foc,t,bass,energy,wet,grid,rush,beams,focus;
float clouds(vec2 p){
 return texture(noiseTex,p*.085).g*.6+texture(noiseTex,p*.174).g*.25+texture(noiseTex,p*.412).g*.15;
}
void main(){
 vec2 p=uv*2.-1.;p.x*=aspect;
 vec3 ray=normalize(basis*vec3(p,foc));
 vec4 pixel=texture(img,uv);
 vec3 c=pixel.rgb;
 vec2 polar=ray.xy*.7+ray.zz*.2;
 if(abs(pixel.a)<.1){
   float k=clouds(polar*1.54+vec2(t*.021,0.));
   vec3 fog=mix(tint,accent,.4+.36*sin(3.*ray.x+ray.y+t*.22));
   c=vec3(.012,.009,.028)+(.21+.095*energy)*pow(k+.14,3.)*fog;
   c+=pow(texture(noiseTex,polar*vec2(.49,.36)).b,26.)*.75;
   c+=.078*tint*pow(1.-abs(ray.y),6.);
 }
 if(ray.y<-.0001 && wet>.0 && pixel.a<.75){
   float d=cam.y/-ray.y;
   vec2 w=cam.xz+ray.xz*d;
   float r=length(w);
   vec2 a=w*vec2(.19,.64);
   vec2 n=texture(noiseTex,a*.106+vec2(.014*t,.023*t)).gg+texture(noiseTex,a*.27-vec2(.021*t,.017*t)).rg-.96;
   float wave=sin(r*21.-t*8.+n.r)*.6+sin(r*32.-t*12.)*.27;
   vec2 dist=vec2(.003,.008)*(n+wave*.45)/(1.+d*.045);
   vec4 other=texture(img,uv+dist);
   if(other.a<-.5)c=other.rgb;
   if(abs(other.a)<.2 && pixel.a<-.5)c*=.3;
   c*=vec3(.67,.79,.93);
   c+=tint*.039*(1.+wave)*exp(-d*.071);
   float o=abs(fract((r-.55*t)*.47)-.5);
   c+=mix(tint,accent,.25)*.23*(1.-smoothstep(.002,.007+fwidth(o),o))*exp(-.27*r);
   if(grid>.01){
     w.y+=rush;
     vec2 chk=floor(w);float cell=mod(chk.x+chk.y,2.);
     float edge=min(abs(fract(w.x+.5)-.5),abs(fract(w.y+.5)-.5));
     c+=grid*(mix(tint,accent,cell)*(.012+.118*cell)+vec3(.6,.48,.27)*(.85-smoothstep(.001,.009+fwidth(edge),edge)))*exp(-d*.054);
   }
 }
 float distanceTo=abs(pixel.a)>.01?abs(pixel.a)-1.:29.;
 if(beams>.001){
    vec3 L=normalize(vec3(-.67,.827,-.36));
    vec3 rays=normalize(ray-L*dot(ray,L));
    float x=atan(rays.x,rays.z);
    float k=.48+.34*sin(x*11.+.21*t)+.16*cos(27.*x+t*.23)+.082*cos(83.*x+t*.143);
    k*=smoothstep(-.6,.68,dot(ray,L))*(1.-exp(-.21*distanceTo));
    c+=vec3(.37,.62,1.)*.195*beams*k*k;
    c+=vec3(1.,.667,.416)*beams*.13*pow(max(0.,dot(ray,normalize(vec3(.77,.431,-.68)))),10.);
 }
 if(focus>.01 && pixel.a>1.){
    float coc=clamp((distanceTo-focus)/max(distanceTo,.05),0.,1.)*.0055;
    if(coc>.00038){
       vec3 avg=c; float weight=1.;
       for(int j=1;j<=14;j++){
          float a=float(j)*2.4001;
          vec2 off=vec2(.5625*cos(a),sin(a))*coc*sqrt(float(j)/14.);
          vec4 tap=texture(img,uv+off);
          float k=step(focus+1.,tap.a);
          avg+=tap.rgb*k;weight+=k;
       }
       c=mix(c,avg/weight,smoothstep(.00038,.002,coc));
    }
 }
 color=vec4(c,1.);
}
"""
blur="""#version 430
in vec2 uv;out vec4 color;
uniform sampler2D img;
uniform vec2 axis;
uniform float threshold;
void main(){
 vec3 s=texture(img,uv).rgb*.227027;
 s+=(texture(img,uv+axis*1.3846).rgb+texture(img,uv-axis*1.3846).rgb)*.316216;
 s+=(texture(img,uv+axis*3.2307).rgb+texture(img,uv-axis*3.2307).rgb)*.07027;
 color=vec4(max(vec3(0.),s-vec3(threshold)),1.);
}
"""
post="""#version 430
in vec2 uv;out vec4 color;
uniform sampler2D img,halo,wide,graphic;
uniform float t,energy,bass,flash,closing,mono,overlay,prism,stress,exposure,fade,aspect;
uniform vec3 accent;
vec3 scene(vec2 p){
 return texture(img,p).rgb+.38*texture(halo,p).rgb+.49*texture(wide,p).rgb;
}
void main(){
 vec2 q=uv-.5;vec2 v=q*vec2(aspect,1.);
 float r=length(v);
 vec2 u=uv;
 vec2 shift=(.00052+.004*stress+.0009*energy*bass)*q*r;
 vec3 c=scene(u);
 c.r=scene(u+shift).r;c.b=scene(u-shift).b;
 if(stress>.05){
    for(int i=1;i<=5;i++)c+=texture(img,u-(u-.5)*float(i)*.015*stress).rgb*.085*stress;
 }
 c*=max(.2,1.13-.75*r*r);
 vec2 px=.63/vec2(textureSize(img,0));
 vec3 adjacent=texture(img,u+vec2(px.x,0.)).rgb+texture(img,u-vec2(px.x,0.)).rgb
             +texture(img,u+vec2(0.,px.y)).rgb+texture(img,u-vec2(0.,px.y)).rgb;
 vec3 edge=clamp(adjacent*.25-texture(img,u).rgb,-1.4,1.4);
 c+=.58*max(.2,1.13-.75*r*r)*edge;
 float l=dot(c,vec3(.23,.68,.09));
 c=mix(c,vec3(l)*vec3(.9,.969,1.05),mono);
 c+=vec3(1.,.84,.77)*flash;
 c=max(vec3(0.),c-.019);
 c*=exposure*.83;
 c=mix(vec3(dot(c,vec3(.212,.716,.072))),c,1.17);
 c=max(c,vec3(0.));
 c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
 c=pow(c,vec3(.608));
 if(overlay>0.){
   vec4 tx=texture(graphic,vec2(uv.x,1.-uv.y));
   c*=1.-overlay*.68*exp(-q.y*q.y*26.); c=mix(c,tx.rgb,overlay*tx.a);
 }
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy+floor(t*60.)*.837,vec2(.06711056,.00583715))))-.5;
 c+=grain*.026;
 c*=fade;
 float b=.066+closing;
 if(uv.y<b||uv.y>1.-b)c=vec3(.004);
 color=vec4(c,1.);
}
"""
