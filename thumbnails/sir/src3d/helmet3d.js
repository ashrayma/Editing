import * as T from 'three';import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(1400,1400);r.setClearColor(0,0);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.05;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;document.body.append(r.domElement);
const s=new T.Scene();s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.02).texture;s.environmentIntensity=.8;
const c=new T.PerspectiveCamera(28,1,.1,100);c.position.set(0,.2,14.5);c.lookAt(0,0,0);
const steel=new T.MeshPhysicalMaterial({color:0xc3ccd6,metalness:1,roughness:.27,side:2}),gold=new T.MeshPhysicalMaterial({color:0xffb52e,metalness:1,roughness:.22}),blk=new T.MeshBasicMaterial({color:0x020202}),lea=new T.MeshStandardMaterial({color:0x5a0a0a,roughness:.6});
const g=new T.Group();s.add(g);const add=(geo,m,p=g,x=0,y=0,z=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const sp=new T.SplineCurve([[1.32,-2],[1.42,-1.2],[1.52,-.3],[1.54,.45],[1.47,1.05],[1.2,1.62],[.7,1.95],[.001,2.05]].map(a=>new T.Vector2(...a)));
const P=sp.getPoints(160),off=(d,a=-9,b=9)=>P.filter(p=>p.y>=a&&p.y<=b).map(p=>new T.Vector2(Math.max(.001,p.x+d),p.y+d*.8*Math.max(0,(p.y-1)/1.05)));
const h=new T.Group();h.scale.z=1.16;g.add(h);
const L=(pts,m,a=0,w=Math.PI*2,n=96)=>add(new T.LatheGeometry(pts,n,a-w/2+(w>6?Math.PI:0),w),m,h);
L(off(0),steel);
L(off(.07),gold,0,.24,10);                       // vertical bar of the cross
L(off(.07,.1,.78),gold,0,2.5,80);               // eye band
for(const q of [-1,1])L(off(.095,.36,.53),blk,q*.62,.82,30); // eye slits
L(off(.08,-2,-1.76),gold);                       // bottom rim
for(const q of [-1,1])for(let i=0;i<4;i++)for(let j=0;j<3;j++){const a=q*(.36+i*.17),y=-.45-j*.33,R=P.reduce((m,p)=>Math.abs(p.y-y)<Math.abs(m.y-y)?p:m).x+.012;const o=add(new T.CircleGeometry(.055,20),blk,h,R*Math.sin(a),y,R*Math.cos(a));o.rotation.y=a}
for(let i=-5;i<=5;i++){if(!i)continue;const a=i*.225;for(const y of [.2,.69]){const R=P.reduce((m,p)=>Math.abs(p.y-y)<Math.abs(m.y-y)?p:m).x+.08;add(new T.SphereGeometry(.045,12,12),steel,h,R*Math.sin(a),y,R*Math.cos(a))}}
g.rotation.set(-.04,.5,.05);g.position.set(.1,-.1,0);
// sword behind
const w=new T.Group();s.add(w);const bl=new T.Shape();bl.moveTo(-.24,0);bl.lineTo(.24,0);bl.lineTo(.15,6.7);bl.lineTo(0,7.3);bl.lineTo(-.15,6.7);bl.closePath();
add(new T.ExtrudeGeometry(bl,{depth:.03,bevelEnabled:true,bevelSize:.1,bevelThickness:.09,bevelSegments:1}),steel,w);
add(new RoundedBoxGeometry(2,.26,.34,6,.1),gold,w,0,-.12,0);add(new T.CylinderGeometry(.15,.13,1.15,24),lea,w,0,-.8,0);add(new T.SphereGeometry(.27,32,32),gold,w,0,-1.5,0);
w.position.set(2.15,-2.2,-2.4);w.rotation.set(0,.25,.72);
const l=(col,i,x,y,z,sh)=>{const o=new T.DirectionalLight(col,i);o.position.set(x,y,z);if(sh){o.castShadow=true;o.shadow.mapSize.set(2048,2048);o.shadow.radius=5;o.shadow.bias=-.001}s.add(o)};
l(0xfff3dd,3.2,5,6,8,1);l(0x5d9bff,3,-7,2,2);l(0xffb040,3,7,-2,-3);
r.render(s,c);window.done=1;
