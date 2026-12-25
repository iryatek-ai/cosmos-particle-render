import * as T from 'three'
import {OBJLoader} from './OBJLoader.js'
export default async function setup(w){
const h=w*16/9,gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
gl.setSize(w,h)
const cam=new T.PerspectiveCamera(42,w/h,.008,2000),scene=new T.Scene()
let seed=18221
const r=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296),pi=Math.PI,TAU=2*pi,S=Math.sin,C=Math.cos,P=Math.pow
const V=(...a)=>new T.Vector3(...a),cl=x=>Math.max(0,Math.min(1,x)),sm=x=>cl(x)**2*(3-2*cl(x))
function add(o,parent=scene){parent.add(o);return o}
function mesh(g,m,p){return add(new T.Mesh(g,m),p)}
const mat=(color,opt={})=>new T.MeshStandardMaterial({color,...opt})
function ball(p,col,x,y,z,a,b,c,m){let o=mesh(new T.SphereGeometry(1,36,26),m||mat(col),p);o.position.set(x,y,z);o.scale.set(a,b,c);return o}
function light(p,amp=3){add(new T.HemisphereLight(0xfff7e7,0x597659,1.3),p);let sun=add(new T.DirectionalLight(0xffe6bc,amp),p);sun.position.set(-5,7,4);let rim=add(new T.DirectionalLight(0x9accff,2),p);rim.position.set(6,0,-3)}
function texture(fn,n=256){let canvas=document.createElement('canvas');canvas.width=canvas.height=n;fn(canvas.getContext('2d'),n);let t=new T.CanvasTexture(canvas);t.colorSpace=T.SRGBColorSpace;return t}
const radial=texture((c,n)=>{let g=c.createRadialGradient(n/2,n/2,0,n/2,n/2,n/2);for(let [x,v] of [[0,1],[.12,.62],[.38,.19],[.71,.045],[1,0]])g.addColorStop(x,'rgba(255,255,255,'+v+')');c.fillStyle=g;c.fillRect(0,0,n,n)})
function flare(p,col,x,y,z,a,k=1){let o=add(new T.Sprite(new T.SpriteMaterial({map:radial,color:col,opacity:k,blending:T.AdditiveBlending,transparent:true,depthWrite:false})),p);o.position.set(x,y,z);o.scale.setScalar(a);return o}
function look(x,y,z,tx=0,ty=0,tz=0,roll=0){cam.position.set(x,y,z);cam.up.set(S(roll),C(roll),0);cam.lookAt(tx,ty,tz)}
scene.background=new T.Color(0x020515)
const space=add(new T.Group()),load=new T.TextureLoader()
function points(p,n,fn,size,k=1){
 let a=[],c=[]
 for(let i=0;i<n;i++){let [x,y,z,col]=fn(i);a.push(x,y,z);c.push(...new T.Color(col).multiplyScalar(k*(.1+.9*r())).toArray())}
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3))
 return add(new T.Points(g,new T.PointsMaterial({size,vertexColors:true,map:radial,transparent:true,depthWrite:false,blending:T.AdditiveBlending})),p)
}
points(space,19000,()=>[(r()-.5)*95,(r()-.5)*150,-12-r()*80,r()<.25?0xffdbac:0xc2dcff],.115,.88)
let current,animate
async function make(id){
 let p=add(new T.Group());current=p;space.visible=id!==0
 if(id===0||id===5){
 light(p,1.8)
 let bio=id===0
 let geom=new T.SphereGeometry(1,48,32)
 let shell=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:'varying vec3 n,v;void main(){vec4 q=modelViewMatrix*vec4(position,1.);v=-q.xyz;n=normalMatrix*normal;gl_Position=projectionMatrix*q;}',fragmentShader:'varying vec3 n,v;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(v))),2.);gl_FragColor=vec4(mix(vec3(.39,.075,.035),vec3(1.,.8,.44),f),.13+f*.86);}'})
 for(let i=0;i<(bio?130:100);i++){
 let g=add(new T.Group(),p),a=i*2.39996,d=2.04*Math.sqrt(i)
 if(i)g.position.set(d*C(a),d*S(a),bio?r()*.5-1:(r()-.45)*12)
 let scale=i?.64+r()*.36:1
 g.scale.setScalar(scale)
 let o=mesh(geom,shell,g)
 if(bio){
 let cell=mesh(geom,mat(i?0x9b3632:0xe67846,{roughness:.36}),g);cell.scale.setScalar(.91)
 ball(g,0x762837,.05,0,.81,.38,.35,.19)
 }
 points(g,i?180:4500,()=>{let u=TAU*r(),b=2*r()-1,m=Math.sqrt(1-b*b)*(bio?.965:r());return [m*C(u),m*S(u),b*.965,r()<.5?0xffb56b:0xc0eaff]},bio?.022:.032,1.4)
 if(!bio)flare(g,0xffbb60,0,0,0,1.6,.8)
 }
 return t=>{let d=bio?3.5*Math.exp(.23*t):1.23+3*sm((t-81)/4)+12*sm((t-85)/7)-11*sm((t-92)/3)+16*sm((t-95)/5);look(d*.16*S(t*.5),0,d,0,-.045*d,0,.047*t);p.rotation.y=.18*S(t*.6)}
 }
 if(id===1){
 let map=await load.loadAsync('earth.jpg'),cloud=await load.loadAsync('clouds.png');map.colorSpace=T.SRGBColorSpace
 let globe=add(new T.Group(),p)
 ball(globe,null,0,0,0,1,1,1,mat(0xffffff,{map}))
 let sky=ball(globe,null,0,0,0,1.012,1.012,1.012,mat(0xffffff,{map:cloud,transparent:true,opacity:.76,depthWrite:false}))
 let l=add(new T.DirectionalLight(0xfff6df,3.8),p);l.position.set(-5,3,3);add(new T.AmbientLight(0x98baff,.19),p)
 flare(globe,0x347cff,0,0,-.4,4,.83)
 return t=>{let d=1.2+5.9*sm((t-17)/6)+12*sm((t-23)/2);globe.rotation.y=-1.85+(t-20)*.16;sky.rotation.y=t*.008;look(.03,0,d,0,-.04*d)}
 }
 if(id===2){
 ball(p,null,0,0,0,.43,.43,.43,new T.MeshBasicMaterial({color:0xffe6aa}))
 flare(p,0xff9023,0,0,0,5,1.4);flare(p,0xffce70,0,0,.42,2,1.2)
 let planets=[]
 for(let i=1;i<=8;i++){
 let radius=i*.72+.35
 let ring=mesh(new T.RingGeometry(radius,radius+.005,160),new T.MeshBasicMaterial({color:0x575578,side:T.DoubleSide}),p)
 planets.push(ball(p,null,0,0,0,.052+i*.006,.052+i*.006,.052+i*.006,new T.MeshBasicMaterial({color:i===3?0x64c9ff:0xf2bc82})))
 }
 p.rotation.x=1.12;p.rotation.z=-.42
 return t=>{planets.forEach((o,j)=>{let a=t*1.8/(j+1),d=(j+1)*.72+.35;o.position.set(d*C(a),d*S(a),0)});look(0,0,3*Math.exp(.31*(t-25)))}
 }
 if(id===3){
 for(let j=0;j<52;j++){
 let g=add(new T.Group(),p)
 if(j){g.position.set((r()-.5)*46,(r()-.5)*64,-r()*17);g.rotation.set(r()*3,r()*3,r()*3);g.scale.setScalar(.13+r()*.46)}
 points(g,j?1700:85000,i=>{let d=P(r(),1.24)*3,a=i%3*TAU/3+d*2.24+(r()+r()-1)*.56;return [d*C(a),d*S(a),(r()+r()-1)*.17,d<.5?0xffbd73:r()<.25?0xca77ff:0x83baff]},j?.079:.042,1.3)
 flare(g,0xffba70,0,0,0,2.1,1.3)
 }
 return t=>{let d=1.15*Math.exp(.311*(t-33));p.rotation.x=.88-.46*sm((t-33)/8);p.rotation.z=t*.105;look(0,0,d,0,-.036*d)}
 }
 let nodes=Array.from({length:380},()=>V((r()-.5)*12,(r()-.5)*15,(r()-.5)*10)),lines=[],inner=[]
 for(let a of nodes){
 for(let b of nodes.slice().sort((x,y)=>x.distanceToSquared(a)-y.distanceToSquared(a)).slice(1,5)){
 let mid=a.clone().lerp(b,.5).add(V(r()*.23,r()*.23,r()*.23))
 let curve=new T.QuadraticBezierCurve3(a,mid,b)
 for(let j=0;j<39;j++){
 let x=curve.getPoint(j/39).add(V(r()*.05,r()*.05,r()*.05));lines.push(x)
 let v=x.clone().multiplyScalar(2.8/Math.sqrt(4+x.lengthSq()));v.x+=.22*Math.tanh(v.x*6);v.y*=.77;inner.push(v)
 }
 }}
 let lattice=points(p,lines.length,i=>[...lines[i].toArray(),i%39<5?0xffd69a:0x8dbaff],.047,1.12)
 let att=lattice.geometry.attributes.position
 let flash=flare(p,0xffd99b,0,0,0,1,1.5)
 return t=>{let q=sm((t-50)/5)*(1-sm((t-61)/6)),d=4+16*sm((t-43)/9)-10*sm((t-52)/6)+6*sm((t-60)/5)-14*sm((t-66)/9)+16*sm((t-75)/6)
 for(let i=0;i<lines.length;i++){let a=lines[i],b=inner[i];att.setXYZ(i,a.x*(1-q)+b.x*q,a.y*(1-q)+b.y*q,a.z*(1-q)+b.z*q)}
 att.needsUpdate=true;p.rotation.y=t*.15;p.rotation.x=.18*S(t*.44);flash.scale.setScalar(.001+58*sm((t-75)/6));look(0,0,d,0,-d*.05)}
}
return async t=>{
 let id=t<8?0:t<25?1:t<33?2:t<43?3:t<81?4:5
 if(id!==scene.userData.id){if(current)scene.remove(current);seed=18221+id;animate=await make(id);scene.userData.id=id}
 animate(t);space.rotation.z=t*.012;gl.render(scene,cam);return gl.domElement.toDataURL('image/jpeg',.965).split(',')[1]
}
}
