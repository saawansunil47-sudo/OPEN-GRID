import {GLTFLoader} from './vendor/GLTFLoader.js';
let template=null,pending=null;
export function deltaReady(){return !!template}
export function loadDelta(){
 if(template)return Promise.resolve(template);
 if(!pending)pending=new GLTFLoader().loadAsync(new URL('./models/lancia-delta-57.glb',import.meta.url).href).then(g=>{template=g.scene;return template}).catch(e=>{pending=null;throw e});
 return pending;
}
export function makeDelta(){
 if(!template)return null;
 const car=template.clone(true);
 car.traverse(o=>{if(o.isMesh){o.geometry=o.geometry.clone();o.material=Array.isArray(o.material)?o.material.map(m=>m.clone()):o.material.clone();o.castShadow=true;o.receiveShadow=true}});
 car.userData.deltaWheels=['Wheel_FL','Wheel_FR','Wheel_RL','Wheel_RR'].map(n=>car.getObjectByName(n));
 return car;
}
export function animateDelta(car,speed,steer,dt){
 if(!car?.userData.deltaWheels)return;
 for(const pivot of car.userData.deltaWheels){if(!pivot)continue;if(pivot.name.startsWith('Wheel_F'))pivot.rotation.y=-steer*.45;for(const mesh of pivot.children)mesh.rotateY(speed*dt/.355)}
}
