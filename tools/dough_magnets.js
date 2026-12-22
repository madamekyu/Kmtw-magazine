// Render the food-shaped fridge magnets that pin the recipe sheets (images/magnets/*.png, transparent).
// Soft glossy 3D shapes, no faces. Usage (repo root): node tools/dough_magnets.js
const { chromium } = require('playwright');
const fs = require('fs');
const SIZE = 360;
// One entry per food. File name: dough-<food>.png, where <food> is the word used in the article's folder name.
// shape(p) is a signed distance function in a box of about -1..1, seen from +z; lo/hi are the shadow and light colours.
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
 vec3 h=normalize(l+v);
 c+=.42*pow(max(dot(n,h),0.),90.)+.05*pow(max(dot(n,h),0.),14.);
 float fl=smoothstep(.70,.80,noise(p*26.))*smoothstep(.2,.9,n.z);c=mix(c,vec3(1.),fl*.22);
 return vec4(min(c,1.),1.);}
void main(){vec4 s=vec4(0.);
 for(int i=0;i<3;i++)for(int j=0;j<3;j++){vec2 u=(gl_FragCoord.xy+(vec2(i,j)-1.)/3.)/res*2.-1.;s+=shade(u*1.08);}
 gl_FragColor=s/9.;}`;
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  fs.mkdirSync('images/magnets', { recursive: true });
  for (const [name, { lo, hi, shape }] of Object.entries(MAGNETS)) {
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
    }, [FRAG.replace('//SHAPE//', shape), lo, hi, SIZE]);
    fs.writeFileSync(`images/magnets/${name}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  await browser.close();
})();
