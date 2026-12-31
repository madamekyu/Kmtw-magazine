// Render the food-shaped fridge magnets that pin the recipe sheets (images/magnets/*.png, transparent).
// Soft glossy 3D shapes, no faces. Usage (repo root): node tools/dough_magnets.js
const { chromium } = require('playwright');
const fs = require('fs');
const SIZE = 360;
// One entry per food. File name: dough-<food>.png, where <food> is the word used in the article's folder name.
// shape(p) is a signed distance function in a box of about -1..1, seen from +z; lo/hi are the shadow and light colours.
// tint (optional) recolours c at surface point p, for browning or herbs.
const MAGNETS = {
  'dough-sujebi': { lo: [.80, .68, .55], hi: [1, .968, .91], shape: `
float shape(vec3 p){                        // hand-torn piece: wide, uneven, puffy rim, one thumb dent
 p.xy*=rot(.22);
 float a=atan(p.y/.78,p.x);
 float R=.84+.06*sin(a*2.+.5)+.055*sin(a*3.+2.2)+.035*sin(a*5.+.6);
 float q=(length(p.xy/vec2(1.,.78))-R)*.82+.16;
 vec2 w=vec2(q,abs(p.z)-.03);
 float d=length(max(w,0.))+min(max(w.x,w.y),0.)-.16;
 vec2 u=(p.xy-vec2(.12,.04))*vec2(.8,1.15);
 d+=.13*exp(-dot(u,u)*9.)*step(0.,p.z);
 return d*.6;}` },
  'dough-gnocchi': { lo: [.80, .60, .36], hi: [.99, .90, .72], shape: `
float shape(vec3 p){                       // plump pillow, fork ridges running lengthwise like a shell
 p.xy*=rot(.38); p.y+=.12*p.x*p.x-.03;
 vec3 q=p/vec3(.84,.60,.50);
 float d=(length(q)-1.)*.50;
 float y=p.y/sqrt(max(1.-.80*p.x*p.x,.2));
 float ridge=.5+.5*cos(y*24.);
 d+=.050*pow(1.-ridge,1.5)*smoothstep(.80,.45,abs(p.x))*smoothstep(-.05,.2,p.z);
 return d*.6;}` },
  'dough-gamja-jeon': { lo: [.80, .58, .26], hi: [1, .93, .68], shape: `
float shape(vec3 p){                       // thin fried cake with a wavy, lacy rim
 float a=atan(p.y,p.x);
 float R=.84+.030*sin(a*5.+.4)+.022*sin(a*9.+1.7)+.014*sin(a*17.);
 vec2 w=vec2(length(p.xy)-R+.13,abs(p.z)-.05);
 float d=length(max(w,0.))+min(max(w.x,w.y),0.)-.13;
 d-=.035*(noise(p*vec3(6.,6.,2.)+3.)-.5)*step(0.,p.z);
 return d*.6;}
float leaf(vec2 p,vec2 c,float r){p=rot(r)*(p-c);p.y+=.35*p.x*p.x;return length(max(abs(p)-vec2(.12,.012),0.))-.026;}`,
    tint: `
 float r=length(p.xy);
 c=mix(c,c*vec3(.80,.50,.24),smoothstep(.60,.88,r+.16*(noise(p*8.)-.5)));   // browned rim
 c=mix(c,c*vec3(.90,.70,.42),.55*smoothstep(.55,.75,noise(p*4.5+7.)));      // golden patches
 float g=min(leaf(p.xy,vec2(-.34,.30),.5),min(leaf(p.xy,vec2(.30,.38),-.7),min(leaf(p.xy,vec2(.42,-.16),1.1),min(leaf(p.xy,vec2(-.05,-.42),-.2),min(leaf(p.xy,vec2(-.46,-.16),1.5),leaf(p.xy,vec2(.02,.04),.25))))));
 c=mix(vec3(.24,.46,.16),c,smoothstep(-.004,.012,g));                       // garlic chives` },
  'dough-rosti': { lo: [.62, .36, .12], hi: [1, .82, .42], shape: `
float strand(vec2 p,float r){p*=rot(r);float y=p.y*8.5+.9*sin(p.x*3.+r*5.);float id=floor(y);float f=fract(y)-.5;
 float cut=smoothstep(.02,.10,abs(fract(p.x*.9+hash(vec3(id,r,1.)))-.5));return (1.-4.*f*f)*cut*step(.35,hash(vec3(id,r,floor(p.x*.9+hash(vec3(id,r,1.))))));}
float shreds(vec2 p){return max(max(strand(p,.35),strand(p+.3,1.45)*.92),max(strand(p-.2,2.35)*.96,strand(p+.7,2.95)*.88));}
float shape(vec3 p){                       // thick round cake of coarse strands
 float a=atan(p.y,p.x);
 float R=.84+.018*sin(a*7.)+.022*sin(a*13.+1.)+.012*sin(a*29.);
 vec2 w=vec2(length(p.xy)-R+.16,abs(p.z)-.12);
 float d=length(max(w,0.))+min(max(w.x,w.y),0.)-.16;
 d-=.060*shreds(p.xy)*step(0.,p.z);
 return d*.42;}`,
    tint: `
 float h=shreds(p.xy);
 c*=mix(vec3(.62,.44,.28),vec3(1.),smoothstep(.05,.75,h));                  // dark gaps between strands
 c=mix(c,c*vec3(.72,.46,.22),.8*smoothstep(.50,.72,noise(p*3.2+2.)));       // well-browned patches` },
  'dough-yukgaejang': { lo: [.55, .10, .05], hi: [1, .42, .26], shape: `
float bar(vec2 p,vec2 c,float r,vec2 b){p=rot(r)*(p-c);p.y+=.5*p.x*p.x;return length(max(abs(p)-b,0.))-.035;}
float onion(vec2 p){return min(bar(p,vec2(-.26,.26),.5,vec2(.20,.035)),min(bar(p,vec2(.28,.20),-.6,vec2(.20,.035)),min(bar(p,vec2(-.02,-.36),.1,vec2(.20,.035)),bar(p,vec2(-.40,-.12),1.4,vec2(.14,.03)))));}
float beef(vec2 p){return min(bar(p,vec2(-.02,.02),.25,vec2(.24,.018)),min(bar(p,vec2(.05,-.12),-.1,vec2(.22,.018)),min(bar(p,vec2(.34,-.12),1.0,vec2(.16,.018)),bar(p,vec2(.02,.40),-.1,vec2(.16,.018)))));}
float shape(vec3 p){                       // round black earthen bowl from above, brim-full of red soup
 float r=length(p.xy);
 float rimd=length(vec2(r-.80,p.z-.10))-.135;
 float body=length(max(vec2(r-.74,abs(p.z+.06)-.10),0.))-.07;
 float d=smin(rimd,body,.05);
 float top=smoothstep(.05,-.03,min(onion(p.xy),beef(p.xy)))*step(0.,p.z);
 return (d-.055*top)*.5;}`,
    tint: `
 float r=length(p.xy); float gl=mix(.55,1.,smoothstep(.2,1.,dif));
 c=mix(c,vec3(1.,.50,.16),.55*smoothstep(.62,.72,noise(p*7.+4.))*step(r,.66));   // chili oil
 c=mix(vec3(.60,.36,.22)*gl,c,smoothstep(-.005,.012,beef(p.xy)));
 c=mix(mix(vec3(.93,.97,.78),vec3(.30,.60,.20),smoothstep(-.3,.25,p.x+p.y*.4))*gl,c,smoothstep(-.005,.012,onion(p.xy)));
 c=mix(c,vec3(.20,.17,.16)*(.5+.8*dif),smoothstep(.665,.685,r));                 // dark glazed rim` },
  'dough-goulash': { lo: [.56, .13, .04], hi: [1, .47, .20], shape: `
float cube(vec2 p,vec2 c,float r,float b){p=rot(r)*(p-c);return length(max(abs(p)-b,0.))-.05;}
float spud(vec2 p){return min(cube(p,vec2(-.26,.10),.4,.10),min(cube(p,vec2(.20,-.32),.9,.09),cube(p,vec2(.30,.20),.2,.09)));}
float meat(vec2 p){return min(cube(p,vec2(.02,.24),.7,.09),min(cube(p,vec2(-.18,-.28),.2,.10),cube(p,vec2(.10,-.05),1.1,.07)));}
float shape(vec3 p){                       // herdsman's kettle from above: wide rim, two lugs, thick red soup
 p.y+=.02; float r=length(p.xy);
 float d=length(vec2(r-.74,p.z-.10))-.115;
 d=smin(d,length(max(vec2(r-.68,abs(p.z+.06)-.10),0.))-.07,.05);
 vec2 q=vec2(abs(p.x)-.90,p.y); d=smin(d,length(vec2(length(q)-.085,p.z-.10))-.045,.03);
 float top=smoothstep(.05,-.04,min(spud(p.xy),meat(p.xy)))*step(0.,p.z);
 return (d-.085*top)*.5;}`,
    tint: `
 vec2 s=p.xy+vec2(0.,.02); float r=length(s); float gl=mix(.6,1.,smoothstep(.2,1.,dif));
 c=mix(c,vec3(1.,.60,.18),.5*smoothstep(.62,.72,noise(p*6.+9.))*step(r,.6));
 c=mix(vec3(.50,.25,.13)*gl,c,smoothstep(-.005,.012,meat(s)));
 c=mix(vec3(1.,.84,.44)*gl,c,smoothstep(-.005,.012,spud(s)));
 float g=smoothstep(.75,.78,noise(p*vec3(15.,15.,1.)+2.))*step(r,.56); c=mix(c,vec3(.25,.50,.16),g);   // parsley
 c=mix(c,vec3(.97,.95,.90)*(.45+.6*dif),smoothstep(.615,.635,r));                // cream enamel` },
};
const FRAG = `precision highp float;
uniform vec2 res; uniform vec3 lo; uniform vec3 hi;
float hash(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
float noise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
//SHAPE//
float map(vec3 p){float d=shape(p);return d+.006*(noise(p*7.)-.5);}
vec3 nor(vec3 p){vec2 e=vec2(.004,0.);return normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));}
vec4 shade(vec2 uv){
 vec3 o=vec3(uv,3.),dir=vec3(0.,0.,-1.);float t=1.6;bool hit=false;
 for(int i=0;i<140;i++){float d=map(o+dir*t);if(d<.0008){hit=true;break;}t+=d;if(t>4.5)break;}
 if(!hit)return vec4(0.);
 vec3 p=o+dir*t,n=nor(p),l=normalize(vec3(-.55,.75,.75)),v=vec3(0.,0.,1.);
 float dif=clamp(dot(n,l)*.5+.5,0.,1.);
 float ao=0.;for(int i=1;i<5;i++){float h=.05*float(i);ao+=(h-map(p+n*h)/.6)*.8;}ao=clamp(1.-ao,.35,1.);
 float rim=pow(1.-clamp(n.z,0.,1.),2.5);
 vec3 c=mix(lo,hi,smoothstep(.25,1.,dif))*mix(vec3(.86,.74,.62),vec3(1.),ao);
 c+=vec3(.10,.05,.02)*rim;
 //TINT//
 vec3 h0=normalize(l+v);
 c+=.42*pow(max(dot(n,h0),0.),90.)+.05*pow(max(dot(n,h0),0.),14.);
 float fl=smoothstep(.70,.80,noise(p*26.))*smoothstep(.2,.9,n.z);c=mix(c,vec3(1.),fl*.22);
 return vec4(min(c,1.),1.);}
void main(){vec4 s=vec4(0.);
 for(int i=0;i<3;i++)for(int j=0;j<3;j++){vec2 u=(gl_FragCoord.xy+(vec2(i,j)-1.)/3.)/res*2.-1.;s+=shade(u*1.08);}
 gl_FragColor=s/9.;}`;
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  fs.mkdirSync('images/magnets', { recursive: true });
  for (const [name, { lo, hi, shape, tint = '' }] of Object.entries(MAGNETS)) {
    const url = await page.evaluate(([frag, lo, hi, size]) => {
      const c = document.createElement('canvas'); c.width = c.height = size;
      const g = c.getContext('webgl', { premultipliedAlpha: true, preserveDrawingBuffer: true });
      const prog = g.createProgram();
      for (const [type, src] of [[g.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'], [g.FRAGMENT_SHADER, frag]]) {
        const s = g.createShader(type); g.shaderSource(s, src); g.compileShader(s);
        if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s));
        g.attachShader(prog, s);
      }
      g.linkProgram(prog); g.useProgram(prog);
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
      g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
      g.enableVertexAttribArray(0); g.vertexAttribPointer(g.getAttribLocation(prog, 'a'), 2, g.FLOAT, false, 0, 0);
      g.uniform2f(g.getUniformLocation(prog, 'res'), size, size);
      g.uniform3fv(g.getUniformLocation(prog, 'lo'), lo); g.uniform3fv(g.getUniformLocation(prog, 'hi'), hi);
      g.drawArrays(g.TRIANGLES, 0, 3);
      return c.toDataURL('image/png');
    }, [FRAG.replace('//SHAPE//', shape).replace('//TINT//', tint), lo, hi, SIZE]);
    fs.writeFileSync(`images/magnets/${name}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  await browser.close();
})();
