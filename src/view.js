import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=id=>document.getElementById(id),one=q=>document.querySelector(q),each=(q,f)=>document.querySelectorAll(q).forEach(f);
const SVGS={
 list:'M4 5h16M4 12h16M4 19h16',info:'M12 16v-5m0-4v.4 M12 2a10 10 0 1 0 .01 0',
 pin:'M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0 M12 7.5a2.5 2.5 0 1 0 .01 0',
 screen:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 cube:'M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5m-9 5v10',
 plan:'M3 3h18v18H3zM11 3v6H3m8 6v6M15 13h6',eye:'M2 12Q12 -3 22 12 12 27 2 12ZM12 9a3 3 0 1 0 .01 0',
 plus:'M5 12h14M12 5v14',minus:'M5 12h14',focus:'M3 9V4h5M16 4h5v5m0 6v5h-5m-8 0H3v-5M12 9a3 3 0 1 0 .01 0',
 prev:'m14 6-6 6 6 6',next:'m10 6 6 6-6 6',
 sofa:'M5 10V7q0-2 2-2h10q2 0 2 2v3M5 18v2m14-2v2M4 10q-2 0-2 2v4q0 2 2 2h16q2 0 2-2v-4q0-2-2-2t-2 2v2H6v-2q0-2-2-2z',
 walls:'M3 19V5h6v14H3Zm12 0V5h6v14h-6ZM1 11h22'
};
const svg=id=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+SVGS[id]+'"/></svg>';
each('[data-i]',e=>e.insertAdjacentHTML('afterbegin',svg(e.dataset.i)));
const stage=$('stage'),modelData=JSON.parse($('modelData').textContent);
const presets=[
 // Niveau, titre, point de repère, œil et cible en coordonnées du plan
 [0,'Entrée',[2.26,2.1],[2.65,1.238,1.52],[1.563,3.838,.961]],
 [0,'Buanderie',[2.27,6.42],[2.79,5.336,1.54],[2.07,7.432,1.01]],
 [1,'Palier',[2.91,4.64],[2.932,4.747,1.55],[2.17,2.26,.94]],
 [1,'Salle d’eau',[1.11,6.32],[1.945,6.206,1.54],[.28,6.596,1.06]],
 [1,'WC',[2.82,7.26],[3.14,6.76,1.35],[2.514,7.332,.69]],
 [1,'Cuisine',[1.74,1.689],[2.55,3.131,1.548],[1.18,.988,1.039]],
 [1,'Salle à manger',[5.40,2.17],[4.177,3.933,1.55],[5.357,1.504,1.072]],
 [1,'Salon',[5.48,6.07],[5.036,4.674,1.495],[5.737,6.921,1.002]]
];
const numero=n=>('0'+(n+1)).slice(-2),vec=(x,y,z)=>new T.Vector3(x,z,-y),clamp=(n,a,b)=>Math.max(a,Math.min(n,b));
let level=1, mode='3d', current=6, visited=[0,6], w=0,h=0,canvas,renderer,scene,ortho,eye,orbit,root,active=false;
let dirty=true,frame=0,last=0,hot=[],pins=[],ceil=[],key=new Set(),drag=null,yaw=0,pitch=0;
let planes=[new T.Plane(new T.Vector3(0,-1,0),1),new T.Plane(new T.Vector3(0,-1,0),3.41)],floors=[new T.Group(),new T.Group()],shadows=[],sun,capGroup=[],parts=[],az=.336,el=1.015,blockers=[[],[]];
const stairCut=new T.Plane(new T.Vector3(0,1,0),10);
let stairWell;
let sep=()=>level===2&&$('spread').checked;
let page=()=>mode==='visit';
const compact=matchMedia('(max-width:830px), (any-pointer:coarse) and (max-height:540px)');
const coarse=matchMedia('(any-pointer:coarse)');
const mobile=()=>compact.matches;
// La largeur de la fenêtre seule ne distingue pas un téléphone d'un ordinateur.
function phone(){
 if(!coarse.matches&&!navigator.maxTouchPoints)return false;
 const ua=navigator.userAgent;
 if(/iPad|Macintosh|Tablet|Kindle|Silk\//i.test(ua))return false;
 if(/iPhone|Windows Phone/i.test(ua))return true;
 const phoneBrowser=navigator.userAgentData?.mobile||/Android.*Mobile|Mobile.*Firefox/i.test(ua);
 return !!phoneBrowser&&Math.min(screen.width,screen.height)<600;
}
const showStick=()=>page()&&phone();
const joystick=$('joystick'),thumb=$('thumb');
const stick={id:null,right:0,front:0,x:0,y:0,radius:1};
function collapse(){document.body.classList.remove('open')}
function activeButton(el,b){el.classList.toggle('active',b);el.setAttribute('aria-pressed',String(b))}
function roomNav(){
 let html='';
 for(let l of [0,1]){
    html+='<h2>'+(l?'Étage':'Rez-de-chaussée')+'</h2>';
    presets.forEach(([f,name],i)=>{
      if(f===l)html+='<button class="room" aria-label="Visiter '+name+'" data-room="'+i+'"><span class="num">'+numero(i)+'</span>'+name+svg('next')+'</button>';
    });
 }
 $('rooms').innerHTML=html;each('[data-room]',n=>n.onclick=()=>visit(+n.dataset.room));
 presets.forEach(([f,name,pt],i)=>{
    let pin=document.createElement('button');pin.className='pin';
    pin.innerHTML='<span class="num">'+numero(i)+'</span><span class="caption">'+name+'</span>';
    pin.setAttribute('aria-label','Visiter '+name);pin.hidden=true;pin.onclick=()=>visit(i);$('pins').append(pin);pins.push(pin);
 });
}
function refresh(){
 document.body.classList.toggle('inside',page());
 each('[data-level]',n=>activeButton(n,+n.dataset.level===level));
 each('[data-mode]',n=>activeButton(n,n.dataset.mode===mode));
 each('[data-room]',n=>activeButton(n,page()&&+n.dataset.room===current));
 $('stepNav').hidden=!page();
 joystick.hidden=!showStick();
 $('phoneGuide').hidden=!phone();
 if(joystick.hidden&&stick.id!==null)releaseStick();
 $('explodeWrap').hidden=level!==2;
 $('info').hidden=$('cutOptions').hidden=page();
 $('title').textContent=['Rez-de-chaussée','Étage','Les deux niveaux'][level];
 $('subtitle').textContent=level===2?(sep()?'Niveaux côte à côte':'Niveaux superposés'):mode==='plan'?'Vue en plan':+$('cut').value>2.48?'Murs entiers':'Vue en coupe';
 $('roomTitle').textContent=presets[current][1];
 $('helptext').textContent=!joystick.hidden?'Joystick pour marcher · Glisse pour regarder':
 mobile()?(page()?'Glisse pour regarder autour de toi':'Glisse pour explorer · Pince pour zoomer'):
 page()?'Glisser pour regarder   ·   Flèches ou ZQSD pour se déplacer':mode==='plan'?'Glisser pour déplacer   ·   Molette pour zoomer':'Glisser pour tourner   ·   Molette pour zoomer   ·   Clic droit pour déplacer';
}
function fit(reset=false){
 if(!active)return;
 const aspect=w/h;
 const side=sep();
 const z=level===0?.76:level===1?3.02:side?1.98:2.64;
 const center=vec(side?.91:level===0?1.89:3.55,level===0?3.83:3.48,z);
 const plan=mode==='plan';
 if(reset){
   orbit.target.copy(center);
   ortho.zoom=1;
   let a=side?.20:level===0?.51:az;
   let t=side?1.14:level===0?1.005:el;
   ortho.position.copy(center).add(plan?new T.Vector3(0,30,.000001):new T.Vector3(30*Math.sin(a)*Math.cos(t),30*Math.sin(t),30*Math.cos(a)*Math.cos(t)));
   ortho.lookAt(center);orbit.update();
 }
 const box=new T.Box3();
 let inv=ortho.quaternion.clone().invert();
 for(let l=0;l<=1;l++)if(level===l||level===2){
   for(let x of (l?[-.18,7.30]:[-.15,3.83]))for(let y of (l?[-1.05,7.90]:[-.18,7.90]))for(let zz of [l*2.41-.18,l*2.41+(l?1.9:2.3)]){
     box.expandByPoint(vec(x,y,zz).add(floors[l].position).sub(center).applyQuaternion(inv));
   }
 }
 let margin=mobile()?1.075:1.097,available=Math.max(.56,1-(mobile()?178:141)/h);
 const bh=Math.max(box.getSize(new T.Vector3()).y/available,margin*box.getSize(new T.Vector3()).x/aspect);
 ortho.left=-bh*aspect/2;ortho.right=bh*aspect/2;ortho.top=bh*(mobile()?.48:.465);ortho.bottom=ortho.top-bh;
 ortho.updateProjectionMatrix();orbit.update();
 eye.aspect=aspect;eye.updateProjectionMatrix();
 draw();
}
function resize(){
 if(!active)return;
 w=stage.clientWidth;h=stage.clientHeight;
 if(h<1||w<1)return;
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2.1));renderer.setSize(w,h,false);
 fit(false);refresh();
}
function showObjects(){
 if(!active)return;
 const furniture=$('furn').checked,cut=page()?2.65:+$('cut').value;
 let amount=cut>=2.49?'Entiers':cut.toFixed(2).replace('.',',')+' m';$('amount').textContent=amount;
 floors[0].position.x=sep()?-5.05:0;
 stairWell.visible=level===1&&!page()||sep();
 stairCut.constant=level===1&&!page()?-2.199:10;
 for(let l=0;l<2;l++){
    floors[l].visible=level===l||level===2||page()||(!sep()&&level===1&&l===0);
    planes[l].constant=cut+2.41*l;
    shadows[l].visible=!page()&&(level===l||level===2&&(sep()||!l));
    shadows[l].material.opacity=mode==='plan'?.025:sep()?.051:.079;
    ceil[l].visible=page()&&l===level;
    capGroup[l].visible=!page()&&cut<2.49&&(l===level||level===2);
    capGroup[l].position.y=planes[l].constant+.0006;
    capGroup[l].children.forEach(o=>{o.visible=o.userData.b<cut&&o.userData.t>cut});
 }
 for(const [obj,l,k,name] of parts){
    const show=l===level||level===2||l===0&&k==='S'&&level===1;
    obj.visible=show&&(k!=='M'||furniture)&&(k!=='L'||furniture&&(page()||cut>2.08));
    if(k==='M'&&!page()&&cut<1.78&&name.includes('Rideaux'))obj.visible=false;
 }
 sun.position.set(6,15,3.9);
 sun.shadow.intensity=mode==='plan'?.59:.84;
 sun.target.position.set(1.7,1,-3.6);
 sun.shadow.needsUpdate=true;
 refresh();draw();
}
function overview(l,m='3d'){
 if(!active)return;
 level=l;mode=m;
 if(level===2&&mode==='plan')$('spread').checked=true;
 orbit.enabled=true;orbit.enableRotate=mode!=='plan';
 orbit.mouseButtons.LEFT=mode==='plan'?T.MOUSE.PAN:T.MOUSE.ROTATE;
 orbit.touches.ONE=mode==='plan'?T.TOUCH.PAN:T.TOUCH.ROTATE;
 stopInput();
 showObjects();fit(true);collapse();
}
function visit(i){
 if(!active)return;
 current=(i+presets.length)%presets.length;
 const [l,,,from,to]=presets[current];level=l;visited[l]=current;mode='visit';
 orbit.enabled=false;stopInput();eye.position.copy(vec(...from));eye.position.y+=2.41*level;
 yaw=Math.atan2(to[0]-from[0],to[1]-from[1]);
 pitch=Math.atan2(to[2]-from[2],Math.hypot(to[0]-from[0],to[1]-from[1]));
 eye.fov=mobile()?85:current===4?86:current===2?76:69;eye.updateProjectionMatrix();
 showObjects();collapse();
}
function look(){eye.rotation.order='YXZ';eye.rotation.y=-yaw;eye.rotation.x=pitch;eye.updateMatrixWorld()}
function zoom(f){
 if(!active)return;
 if(page()){eye.fov=clamp(eye.fov/f,32,104);eye.updateProjectionMatrix()}
 else {ortho.zoom=clamp(ortho.zoom*f,.48,6);ortho.updateProjectionMatrix()}
 draw();
}
function project(){
 const active=$('tags').checked&&!page();
 pins.forEach((pin,i)=>{
    const [l,name,[x,y]]=presets[i];
    pin.hidden=!active||level!==l&&level!==2||level===2&&!sep()&&!l;
    if(pin.hidden)return;
    const point=vec(x,y,2.41*l+(mode==='plan'?0:.95)).add(floors[l].position).project(ortho);
    pin.style.left=((point.x+1)*w/2)+'px';pin.style.top=((1-point.y)*h/2)+'px';
    pin.hidden=Math.abs(point.x)>.99||point.y<-.93||point.y>.97;
 });
}
function releaseStick(){
 const id=stick.id;
 stick.id=null;stick.front=stick.right=0;
 joystick.classList.remove('held');
 thumb.style.transform='';
 if(id!==null&&joystick.hasPointerCapture(id))joystick.releasePointerCapture(id);
}
function stopInput(){
 key.clear();releaseStick();
 if(drag&&canvas.hasPointerCapture(drag.id))canvas.releasePointerCapture(drag.id);
 drag=null;
}
function moveStick(e){
 if(stick.id!==e.pointerId)return;
 const x=e.clientX-stick.x,y=e.clientY-stick.y;
 const distance=Math.hypot(x,y);
 const scale=stick.radius/Math.max(stick.radius,distance);
 thumb.style.transform='translate3d('+x*scale+'px,'+y*scale+'px,0)';
 // Le centre du disque reste neutre pour éviter les petits mouvements involontaires.
 const deadZone=.16;
 const speed=clamp((distance/stick.radius-deadZone)/(1-deadZone),0,1)/Math.max(1,distance);
 stick.right=x*speed;stick.front=-y*speed;
 if(speed)draw();
}
function bindStick(){
 joystick.addEventListener('contextmenu',e=>e.preventDefault());
 joystick.addEventListener('pointerdown',e=>{
   if(joystick.hidden||!page()||stick.id!==null||e.button!==0)return;
   e.preventDefault();collapse();
   const bounds=joystick.getBoundingClientRect();
   stick.id=e.pointerId;
   stick.x=bounds.left+bounds.width/2;stick.y=bounds.top+bounds.height/2;
   stick.radius=bounds.width*.30;
   joystick.setPointerCapture(stick.id);
   joystick.classList.add('held');
   moveStick(e);
 });
 joystick.addEventListener('pointermove',moveStick);
 for(const type of ['pointerup','pointercancel','lostpointercapture']){
   joystick.addEventListener(type,e=>{if(stick.id===e.pointerId)releaseStick()});
 }
}
const walking=()=>key.size>0||stick.front!==0||stick.right!==0;
function walk(dt){
 let right=stick.right,front=stick.front;
 for(const k of key){
    if(['arrowup','z','w'].includes(k))front++;
    if(['arrowdown','s'].includes(k))front--;
    if(['arrowleft','q','a'].includes(k))right--;
    if(['arrowright','d'].includes(k))right++;
 }
 if(!right&&!front)return;
 const speed=dt*1.35/Math.max(1,Math.hypot(front,right));
 let dx=(Math.sin(yaw)*front+Math.cos(yaw)*right)*speed,dy=(Math.cos(yaw)*front-Math.sin(yaw)*right)*speed;
 const ok=(x,y)=>{
   if(level){
     if(x<.13||y<.13||x>6.99||y>7.59)return false;
     if(x<2.22&&y>3.44&&y<5.55)return false;
     if(x>3.38&&x<3.72&&!(y>3.79&&y<4.4))return false;
     if(y>3.35&&y<3.65&&x<3.60&&(x<2.56||x>3.27))return false;
     if(x>1.955&&x<2.252&&y>5.47&&(y<5.82||y>6.47))return false;
     if(x>2.02&&x<3.55&&y>6.61&&y<6.87&&(x<2.812||x>3.32))return false;
   } else {
     if(x>3.57||x<.89||y<.145||y>7.6)return false;
     if(y<3.55&&x<1.47||y>3.42&&y<5.57&&x<2.279)return false;
     if(y>4.35&&y<4.65&&(x<2.54||x>3.06))return false;
   }
   if($('furn').checked){
      for(const ob of blockers[level]){
         const [cx,cy,ca,sa,hw,hd]=ob;
         if(Math.abs((x-cx)*ca+(y-cy)*sa)<hw&&Math.abs((y-cy)*ca-(x-cx)*sa)<hd)return false;
      }
   }
   return true;
 };
 if(ok(eye.position.x+dx,-eye.position.z))eye.position.x+=dx;
 if(ok(eye.position.x,-eye.position.z+dy))eye.position.z-=dy;
}
function tick(t){
 frame=0;if(!active)return;
 const dt=Math.min(.05,(t-last)/1000);last=t;
 if(page()){if(walking())walk(dt);look()}
 else orbit.update();
 project();
 renderer.render(scene,page()?eye:ortho);
 if(page()&&walking())draw();
}
function draw(){if(!frame)frame=requestAnimationFrame(tick)}
function bindings(){
 bindStick();
 $('help').onclick=()=>{stopInput();$('about').showModal()};
 $('drawer').onclick=()=>{stopInput();document.body.classList.toggle('open')};
 $('screen').onclick=()=>{if(!document.fullscreenElement)document.documentElement.requestFullscreen().catch(()=>{});else document.exitFullscreen()};
 if(!document.fullscreenEnabled)$('screen').hidden=true;
 $('plus').onclick=()=>zoom(1.23);$('minus').onclick=()=>zoom(.813);
 $('reset').onclick=()=>page()?visit(current):fit(true);
 $('prev').onclick=()=>visit(current-1);$('next').onclick=()=>visit(current+1);
 $('furn').onchange=showObjects;$('cut').oninput=showObjects;
 $('tags').onchange=draw;$('spread').onchange=()=>{if(!$('spread').checked&&mode==='plan'){overview(2,'3d')}else{showObjects();fit(true)}};
 each('[data-mode]',b=>b.onclick=()=>{
    let m=b.dataset.mode;
    if(m==='visit')visit(level===2?current:visited[level]);
    else {if(m==='plan'&&mode!=='plan')$('tags').checked=true;overview(level,m)}
 });
 each('[data-level]',b=>b.onclick=()=>{const l=+b.dataset.level;overview(l,page()?'3d':mode)});
 addEventListener('keydown',e=>{
    if($('about').open)return;
    if(e.key==='Escape'){collapse();if(page())overview(level);return}
    const k=e.key.toLowerCase();
    if(page()&&['arrowleft','arrowup','arrowright','arrowdown','z','q','s','d','w','a'].includes(k)){
       e.preventDefault();key.add(k);draw();
    }
 });
 addEventListener('keyup',e=>key.delete(e.key.toLowerCase()));
 addEventListener('blur',stopInput);
 addEventListener('pagehide',stopInput);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stopInput()});
 coarse.addEventListener('change',refresh);
 compact.addEventListener('change',()=>{stopInput();refresh()});
 canvas.addEventListener('pointerdown',e=>{
   collapse();
   // La souris pilote la caméra. Au toucher, le doigt entraîne la scène.
   const direction=e.pointerType==='mouse'?1:-1;
   if(!page()){
     orbit.rotateSpeed=-.69*direction;
     return;
   }
   if(drag)return;
   canvas.setPointerCapture(e.pointerId);
   drag={x:e.clientX,y:e.clientY,id:e.pointerId,direction};
 });
 canvas.addEventListener('pointermove',e=>{
   if(!page()||!drag||e.pointerId!==drag.id)return;
   const f=drag.direction*eye.fov*.023/h;
   yaw+=(e.clientX-drag.x)*f;
   pitch=clamp(pitch-(e.clientY-drag.y)*f,-1.34,1.35);
   drag.x=e.clientX;drag.y=e.clientY;draw();
 });
 for(const evt of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(evt,e=>{if(drag?.id===e.pointerId)drag=null});
 canvas.addEventListener('wheel',e=>{if(page()){e.preventDefault();zoom(e.deltaY<0?1.06:.943)}},{passive:false});
 new ResizeObserver(resize).observe(stage);
}
let floorShading=[];
function floorTexture(l,furniture){
 const size=896,cv=document.createElement('canvas'),out=document.createElement('canvas');
 out.width=out.height=cv.width=cv.height=size;
 const c=cv.getContext('2d'),o=out.getContext('2d');
 c.fillStyle='#fff';c.fillRect(0,0,size,size);
 for(const [lev,k,x,y,z,a,w,d,h,mat] of modelData.boxes){
    if(lev!==l||(k!=='A'&&!(furniture&&k==='M'))||z-l*2.41>.54||mat==='verre'||h<.023)continue;
    const alpha=clamp(.97-1.6*(z-l*2.41),.14,.95);
    c.fillStyle='rgba(0,0,0,'+alpha+')';c.save();
    c.translate((x+1)*size/10,(y+1.1)*size/10);
    c.rotate(a);
    c.fillRect(-w*size/20,-d*size/20,w*size/10,d*size/10);c.restore();
 }
 o.fillStyle='#fff';o.fillRect(0,0,size,size);o.globalAlpha=.78;o.filter='blur(12px)';o.drawImage(cv,0,0);
 o.globalAlpha=.60;o.filter='blur(3px)';o.drawImage(cv,0,0);
 const map=new T.CanvasTexture(out);map.flipY=false;map.channel=1;return map;
}
function initGroups(){
 stairWell=new T.Mesh(new T.PlaneGeometry(2.23,1.98),new T.MeshStandardMaterial({color:'#aaa08f',roughness:1}));
 stairWell.position.set(.995,2.199,-4.50);
 stairWell.rotation.x=-Math.PI*.5;stairWell.receiveShadow=true;floors[1].add(stairWell);
 for(let l=0;l<=1;l++){
    scene.add(floors[l]);
    let cap=capGroup[l]=new T.Group();floors[l].add(cap);
    const m=new T.MeshBasicMaterial({color:'#f9f6ec',side:T.DoubleSide}),geo=new T.PlaneGeometry(1,1);
    for(const [lv,k,x,y,z,a,w,d,h,mat] of modelData.boxes){
       if(lv!==l)continue;
       if(k==='M'&&z-l*2.41<=1.79&&z+h-l*2.41>1.31){
         blockers[l].push([x,y,Math.cos(a),Math.sin(a),w/2+.065,d/2+.065]);
       }
       if(k!=='A'||h<.09||['verre','depoli'].includes(mat))continue;
       const s=new T.Mesh(geo,m);s.position.set(x,0,-y);s.scale.set(w,d,1);
       s.rotation.order='YXZ';s.rotation.set(-Math.PI/2,a,0);s.userData={b:z-l*2.41,t:z+h-l*2.41};cap.add(s);
    }
    const ceilMat=new T.MeshStandardMaterial({color:'#fbfaf5',side:T.DoubleSide,roughness:.95,emissive:'#73716b'});
    const ceilObj=ceil[l]=new T.Mesh(new T.PlaneGeometry(8,8.4),ceilMat);
    ceilObj.rotation.x=Math.PI/2;ceilObj.position.set(3.55,l?4.896:2.208,-3.9);
    floors[l].add(ceilObj);
    shadows[l]=new T.Mesh(new T.PlaneGeometry(24,22),new T.ShadowMaterial({opacity:.106}));
    shadows[l].rotation.x=-Math.PI*.5;shadows[l].receiveShadow=true;shadows[l].position.set(3.4,l*2.41-.34,-3.65);
    floors[l].add(shadows[l]);
    floorShading[l]=[floorTexture(l,false),floorTexture(l,true)];
 }
}
function attach(gltf){
 for(const obj of [...gltf.scene.children]){
   const name=obj.name,l=name[0]==='R'?0:1,k=name[2];
   floors[l].add(obj);parts.push([obj,l,k,name]);
   obj.traverse(mesh=>{
      if(!mesh.isMesh)return;
      const mat=mesh.material=mesh.material.clone();
      mesh.castShadow=!mat.transparent;
      mesh.receiveShadow=true;
      if(mat.transparent){mat.depthWrite=false;mat.forceSinglePass=true;mesh.renderOrder=2}
      if(mat.map)mat.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
      if(k==='A'){mat.clippingPlanes=[planes[l]];mat.clipShadows=true}
      if(k==='S'&&l===0){mat.clippingPlanes=[stairCut];mat.clipShadows=true}
      if(mat.metalness>.48){mat.metalness=.29;mat.roughness=.47}
      if(k==='P'&&!['base','dalle'].includes(mat.name)){
        let a=mesh.geometry.attributes.position,arr=new Float32Array(2*a.count);
        for(let i=0;i<a.count;i++){arr[i*2]=(1+a.getX(i))/10;arr[2*i+1]=(1.1-a.getZ(i))/10}
        mesh.geometry.setAttribute('uv1',new T.BufferAttribute(arr,2));
        mat.aoMap=floorShading[l][1];mat.aoMapIntensity=1.2;
        hot.push([mat,l]);
      }
   });
 }
 $('furn').addEventListener('change',()=>{for(const [mat,l] of hot)mat.aoMap=floorShading[l][+$('furn').checked];draw()});
 active=true;resize();overview(1);$('loader').hidden=true;
}
function fallback(e){
 console.error(e);active=false;
 if(canvas)canvas.hidden=true;
 $('loader').hidden=$('mode').hidden=$('tools').hidden=$('side').hidden=$('info').hidden=true;
 stage.style.gridColumn='1/-1';$('fallback').hidden=false;
 $('fallback').src=modelData.fallback;
 $('helptext').textContent='Aperçu fixe · Pour la visite 3D, ouvre ce fichier avec WebGL 2 activé.';
 $('levels').hidden=$('drawer').hidden=true;
}
function start(){
 scene=new T.Scene();
 renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
 renderer.localClippingEnabled=true;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.outputColorSpace=T.SRGBColorSpace;
 canvas=renderer.domElement;
 canvas.setAttribute('aria-label','Maquette 3D de la maison');stage.prepend(canvas);
 ortho=new T.OrthographicCamera(-6,6,6,-6,.05,110);
 eye=new T.PerspectiveCamera(69,1,.022,90);
 orbit=new OrbitControls(ortho,canvas);orbit.maxPolarAngle=Math.PI*.468;orbit.minPolarAngle=.000001;
 orbit.zoomSpeed=1.02;orbit.minZoom=.48;orbit.maxZoom=6;orbit.enableDamping=false;
 orbit.screenSpacePanning=true;orbit.addEventListener('change',draw);
 const hemi=new T.HemisphereLight(0xfffaf0,0xe1e6e5,1.81);scene.add(hemi);
 sun=new T.DirectionalLight(0xffefd9,1.89);scene.add(sun,sun.target);
 sun.shadow.mapSize.set(2048,2048);sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-10.6,right:10.6,bottom:-9,top:9,near:.1,far:41});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.018;sun.shadow.bias=-.00015;sun.shadow.radius=3;
 sun.shadow.autoUpdate=false;
 const fill=new T.DirectionalLight(0xe3eeff,.73);fill.position.set(-5,5,-4);scene.add(fill);
 initGroups();roomNav();bindings();
 const raw=atob($('data').textContent.trim());$('data').remove();$('modelData').remove();
 const bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
 new GLTFLoader().parse(bytes.buffer,'',attach,fallback);
}
try {start()}catch(e){fallback(e)}
