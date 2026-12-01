import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {GLTFLoader} from '../dist/vendor/GLTFLoader.js';
import {Box3,Vector3} from '../dist/three.module.js';
const bytes=fs.readFileSync(new URL('../dist/models/lancia-delta-57.glb',import.meta.url));
test('Blender model has metre scale, valid geometry and four wheel pivots',async()=>{
 const {scene}=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');scene.updateMatrixWorld(true);
 for(const name of ['Body','Wheel_FL','Wheel_FR','Wheel_RL','Wheel_RR'])assert.ok(scene.getObjectByName(name),name);
 const size=new Box3().setFromObject(scene).getSize(new Vector3());
 assert.ok(size.z>4&&size.z<4.6);assert.ok(size.x>1.8&&size.x<2.3);assert.ok(size.y>1.3&&size.y<1.8);
 for(const name of ['Wheel_FL','Wheel_FR'])assert.ok(scene.getObjectByName(name).getWorldPosition(new Vector3()).z>0);
 let triangles=0;scene.traverse(o=>{if(o.isMesh){triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;assert.ok(o.material);for(const v of o.geometry.attributes.position.array)assert.ok(Number.isFinite(v))}});assert.ok(triangles<100000);console.log('Delta:',triangles,'triangles;',bytes.length,'bytes');
});
test('Clones own disposable resources and wheels roll and steer independently',async()=>{
 const oldFetch=globalThis.fetch,oldProgress=globalThis.ProgressEvent;
 globalThis.ProgressEvent=class{constructor(type,data){Object.assign(this,data);this.type=type}};
 globalThis.fetch=async()=>new Response(bytes,{headers:{'Content-Length':String(bytes.length)}});
 try{
 const {loadDelta,makeDelta,animateDelta}=await import('../dist/delta-model.mjs');await loadDelta();const a=makeDelta(),b=makeDelta();
 let am,bm;a.traverse(o=>{if(o.isMesh&&!am)am=o});b.traverse(o=>{if(o.isMesh&&!bm)bm=o});assert.notEqual(am.geometry,bm.geometry);assert.notEqual(am.material,bm.material);
 const pivot=a.getObjectByName('Wheel_FL'),wheel=pivot.children[0],before=wheel.quaternion.clone();animateDelta(a,10,.5,.1);assert.ok(Math.abs(wheel.quaternion.dot(before))<.999);assert.equal(pivot.rotation.y,-.225);assert.equal(a.getObjectByName('Wheel_RL').rotation.y,0);
 }finally{globalThis.fetch=oldFetch;globalThis.ProgressEvent=oldProgress}
});
