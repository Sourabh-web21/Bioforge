import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';

const palette={carbon:0x537d61,product:0xc28d59,external:0x9bb183};
export class NetworkView{
  constructor(canvas,onInspect){
    this.canvas=canvas;this.onInspect=onInspect;this.running=!matchMedia('(prefers-reduced-motion: reduce)').matches;this.colorMode='pathway';this.items=[];this.labels=[];this.particles=[];this.graph=null;
    this.renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));this.renderer.setClearColor(0xf8faf2,0);this.renderer.outputColorSpace=THREE.SRGBColorSpace;
    this.scene=new THREE.Scene();this.group=new THREE.Group();this.scene.add(this.group);this.camera=new THREE.PerspectiveCamera(43,1,.1,180);this.camera.position.set(0,2,29);this.camera.lookAt(0,0,0);
    this.controls=new OrbitControls(this.camera,canvas);this.controls.enableDamping=true;this.controls.dampingFactor=.07;this.controls.minDistance=14;this.controls.maxDistance=65;this.controls.enablePan=true;this.controls.autoRotate=false;
    this.scene.add(new THREE.AmbientLight(0xffffff,2.5));const sun=new THREE.DirectionalLight(0xfff8e9,3.5);sun.position.set(-8,16,20);this.scene.add(sun);const fill=new THREE.DirectionalLight(0xe0efce,1.5);fill.position.set(12,-4,5);this.scene.add(fill);
    this.raycaster=new THREE.Raycaster();this.pointer=new THREE.Vector2();this.startPoint=null;
    canvas.addEventListener('pointerdown',e=>{this.startPoint=[e.clientX,e.clientY]});canvas.addEventListener('pointerup',e=>{if(!this.startPoint||Math.hypot(e.clientX-this.startPoint[0],e.clientY-this.startPoint[1])>5)return;const rect=canvas.getBoundingClientRect();this.pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);this.raycaster.setFromCamera(this.pointer,this.camera);const hits=this.raycaster.intersectObjects(this.items);if(hits.length)this.onInspect(hits[0].object.userData.node)});
    canvas.addEventListener('pointermove',e=>{const rect=canvas.getBoundingClientRect();this.pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);this.raycaster.setFromCamera(this.pointer,this.camera);canvas.style.cursor=this.raycaster.intersectObjects(this.items).length?'pointer':'grab'});
    this.observer=new ResizeObserver(()=>this.resize());this.observer.observe(canvas.parentElement);this.resize();this.timer=new THREE.Timer();this.timer.connect(document);this.elapsed=0;
    this.renderer.setAnimationLoop(()=>{this.timer.update();const dt=Math.min(Math.max(this.timer.getDelta(),0),.1);if(this.running&&!document.hidden)this.elapsed+=dt;for(const particle of this.particles){const t=(this.elapsed*particle.speed+particle.offset)%1;particle.mesh.position.lerpVectors(particle.from,particle.to,t)}this.controls.update();if(!document.hidden&&canvas.offsetParent)this.renderer.render(this.scene,this.camera)});
    window.renderer=this.renderer;window.bioforgeNetwork=this;
  }
  resize(){const parent=this.canvas.parentElement,w=parent.clientWidth,h=parent.clientHeight;if(!w||!h)return;const old=this.fitDistance||29;this.fitDistance=Math.max(29,32/(w/h));if(Math.abs(this.fitDistance-old)>.01&&this.controls){this.camera.position.sub(this.controls.target).multiplyScalar(this.fitDistance/old).add(this.controls.target)}this.camera.aspect=w/h;this.camera.updateProjectionMatrix();this.renderer.setSize(w,h,false)}
  reset(){this.camera.position.set(0,2,this.fitDistance||29);this.controls.target.set(0,0,0);this.controls.update()}
  zoom(factor){
    const offset=this.camera.position.clone().sub(this.controls.target);
    const distance=THREE.MathUtils.clamp(offset.length()*factor,this.controls.minDistance,this.controls.maxDistance);
    this.camera.position.copy(this.controls.target).add(offset.setLength(distance));
    this.controls.update();
  }
  disposeGraph(){while(this.group.children.length){const child=this.group.children[0];this.group.remove(child);child.traverse(obj=>{obj.geometry?.dispose();if(obj.material){const materials=Array.isArray(obj.material)?obj.material:[obj.material];materials.forEach(m=>{m.map?.dispose();m.dispose()})}})}this.items=[];this.labels=[];this.particles=[]}
  label(text,position,color){const c=document.createElement('canvas');c.width=512;c.height=64;const ctx=c.getContext('2d');ctx.font='500 26px Segoe UI, sans-serif';ctx.fillStyle=color;ctx.textAlign='center';ctx.fillText(text.length>32?text.slice(0,30)+'…':text,256,38);const texture=new THREE.CanvasTexture(c);texture.colorSpace=THREE.SRGBColorSpace;const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,transparent:true,depthTest:false,opacity:.9}));sprite.position.copy(position);sprite.position.y+=.55;sprite.scale.set(6.4,.8,1);this.group.add(sprite);this.labels.push(sprite)}
  positions(graph){
    const nodes=graph.nodes;const lookup=new Map(nodes.map((n,i)=>[n.id,i]));const pos=nodes.map((n,i)=>{const a=i*2.399963,rad=4+2*Math.sin(i*1.91);return new THREE.Vector3(Math.cos(a)*rad+(n.category==='product'?5:n.category==='external'?-6:-1),Math.sin(a)*rad*.75,Math.sin(i*1.234)*3.5)});const velocity=nodes.map(()=>new THREE.Vector3());
    for(let step=0;step<230;step++){
      for(let i=0;i<nodes.length;i++){velocity[i].multiplyScalar(.57);velocity[i].addScaledVector(pos[i],-.0018);for(let j=i+1;j<nodes.length;j++){const delta=pos[i].clone().sub(pos[j]);const distance=Math.max(delta.lengthSq(),.22);delta.multiplyScalar(.065/(distance*Math.sqrt(distance)));velocity[i].add(delta);velocity[j].sub(delta)}}
      for(const edge of graph.edges){const i=lookup.get(edge.source),j=lookup.get(edge.target);const d=pos[j].clone().sub(pos[i]);const len=d.length();if(len>0){d.multiplyScalar((len-1.7)*.009/len);velocity[i].add(d);velocity[j].sub(d)}}
      for(let i=0;i<pos.length;i++)pos[i].addScaledVector(velocity[i],.8);
    }
    const center=pos.reduce((a,p)=>a.add(p),new THREE.Vector3()).divideScalar(pos.length);pos.forEach(p=>p.sub(center));const radius=Math.max(...pos.map(p=>p.length()));pos.forEach(p=>p.multiplyScalar(10.4/Math.max(radius,1)));return new Map(nodes.map((n,i)=>[n.id,pos[i]]));
  }
  color(node){if(this.colorMode==='flux'&&node.kind==='reaction'){const f=Math.abs(node.flux);return f<1e-7?0xc7d2be:f>.1?0x34634a:0xbd9666}return palette[node.category]||palette.carbon}
  setColor(mode){this.colorMode=mode;for(const mesh of this.items)mesh.material.color.setHex(this.color(mesh.userData.node))}
  update(graph){this.disposeGraph();this.graph=graph;const positions=this.positions(graph);const degrees=new Map();graph.edges.forEach(e=>{degrees.set(e.source,(degrees.get(e.source)||0)+1);degrees.set(e.target,(degrees.get(e.target)||0)+1)});const maxFlux=Math.max(.001,...graph.edges.map(e=>Math.abs(e.flux)));
    for(const node of graph.nodes){const r=node.kind==='reaction'?.19:.26;const geometry=node.kind==='reaction'?new THREE.OctahedronGeometry(r,0):new THREE.SphereGeometry(r,16,12);const material=new THREE.MeshStandardMaterial({color:this.color(node),roughness:.52,metalness:.03,transparent:true,opacity:node.kind==='reaction'&&Math.abs(node.flux)<1e-7?.62:1});const mesh=new THREE.Mesh(geometry,material);mesh.position.copy(positions.get(node.id));mesh.userData.node=node;this.group.add(mesh);this.items.push(mesh);
      if(node.kind==='metabolite'&&(degrees.get(node.id)>2||/tryptophan|glucose|chorismate|pyruvate|glyceraldehyde|erythrose|phosphoenolpyruvate/i.test(node.label)))this.label(node.short,mesh.position,node.category==='product'?'#a48155':'#6c8361');
    }
    for(let i=0;i<graph.edges.length;i++){const edge=graph.edges[i];const from=positions.get(edge.source),to=positions.get(edge.target);const product=graph.nodes.find(n=>n.id==='r:'+edge.reaction)?.category==='product';const color=product?0xc5a078:0x8fa483;const geometry=new THREE.BufferGeometry().setFromPoints([from,to]);const line=new THREE.Line(geometry,new THREE.LineBasicMaterial({color,transparent:true,opacity:edge.active?.49:.16}));this.group.add(line);
      const direction=to.clone().sub(from);if(direction.length()>.1){const arrow=new THREE.ArrowHelper(direction.clone().normalize(),from.clone().lerp(to,.61),.001,color,.12,.07);arrow.line.visible=false;arrow.cone.material.transparent=true;arrow.cone.material.opacity=edge.active?.6:.2;this.group.add(arrow)}
      if(edge.active){const particle=new THREE.Mesh(new THREE.SphereGeometry(.055,6,4),new THREE.MeshBasicMaterial({color:product?0xc89863:0x6a9168}));this.group.add(particle);this.particles.push({mesh:particle,from,to,speed:.13+.25*Math.sqrt(Math.abs(edge.flux)/maxFlux),offset:(i*.618)%1})}
    }
    this.resize();this.renderer.render(this.scene,this.camera);window.bioforgeGraphStats={nodes:graph.nodes.length,edges:graph.edges.length,activeEdges:graph.edges.filter(e=>e.active).length};
  }
}
