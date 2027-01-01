import * as T from 'three';import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(1400,1400);r.setClearColor(0,0);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=.92;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;document.body.append(r.domElement);
const s=new T.Scene();s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;s.environmentIntensity=.55;
const c=new T.PerspectiveCamera(28,1,.1,100);c.position.set(0,0,12.5);
const P=(col,o={})=>new T.MeshPhysicalMaterial({color:col,roughness:.28,clearcoat:.8,clearcoatRoughness:.2,...o});
const g=new T.Group();s.add(g);const add=(geo,mat,x=0,y=0,z=0,p=g)=>{const m=new T.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m};
add(new RoundedBoxGeometry(4.3,4.3,1.3,10,.62),P(0xd00010,{emissive:0x380003}));
const ex=(sh,d,b=.06)=>new T.ExtrudeGeometry(sh,{depth:d,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:6,curveSegments:24});
const env=new T.Group();env.position.set(-.16,0,.64);g.add(env);
add(new RoundedBoxGeometry(3.1,2.1,.34,8,.14),P(0xffffff,{roughness:.4}),0,0,.14,env);
// envelope flap
const f=new T.Shape();f.moveTo(-1.36,.94);f.lineTo(1.36,.94);f.lineTo(.14,-.16);f.quadraticCurveTo(0,-.27,-.14,-.16);f.closePath();
add(ex(f,.07,.05),P(0xe4e9ee,{roughness:.4}),0,0,.34,env);
// gold seal + crown
const gold=P(0xffb400,{metalness:.9,roughness:.22});
const d=add(new T.CylinderGeometry(.66,.72,.2,64),gold,0,-.18,.55,env);d.rotation.x=Math.PI/2;
const k=new T.Shape();k.moveTo(-.36,-.28);k.lineTo(.36,-.28);k.lineTo(.46,.26);k.lineTo(.2,.02);k.lineTo(0,.38);k.lineTo(-.2,.02);k.lineTo(-.46,.26);k.closePath();
add(ex(k,.06,.03),P(0x8a0008,{roughness:.35}),0,-.2,.66,env);
g.rotation.set(.1,.42,.09);
const l=(c,i,x,y,z,sh)=>{const L=new T.DirectionalLight(c,i);L.position.set(x,y,z);if(sh){L.castShadow=true;L.shadow.mapSize.set(2048,2048);L.shadow.radius=6;L.shadow.bias=-.0005}s.add(L)};
l(0xffffff,2.6,4,6,8,1);l(0xff6a3a,2.5,-7,1,2);l(0xffc890,1.6,6,-3,1);
r.render(s,c);window.done=1;
