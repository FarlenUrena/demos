(function(){
'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const fmt=n=>'₡'+Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;};
const img=n=>'img/'+n+'.jpg';
const SIZES=['XS','S','M'], FREE=40000;

const CATS={corsets:'Corsets',tops:'Tops',vestidos:'Vestidos',conjuntos:'Conjuntos',bottoms:'Faldas y pantalones',bano:'Baño'};
const P=[
 {id:1,n:'Corset Burgundy',c:'corsets',p:18900,i:['p46','p49'],t:'Favorito',d:'El corset que transforma un look completo. Tono burgundy profundo, varillas y escote recto; nos encanta con denim.'},
 {id:2,n:'Corset de encaje Chocolate',c:'corsets',p:18900,i:['p38','p39','p40'],d:'Encaje en tono chocolate con un toque romántico. Combinalo con nuestra mini blanca de globo.'},
 {id:3,n:'Corset de encaje Blanco',c:'corsets',p:18900,i:['p37','p40'],d:'Encaje blanco y una mini negra: una combinación que nunca falla.'},
 {id:7,n:'Corset negro Sheer',c:'corsets',p:19900,i:['p54','p51','p55','p56'],t:'Nuevo',d:'Transparencias y encaje negro para las noches especiales. La statement piece de la temporada.'},
 {id:8,n:'Corset blanco con varillas',c:'corsets',p:19900,i:['p50','p52','p53','p56'],d:'Estructurado, delicado y con transparencia. Ideal con mini negra y botas blancas.'},
 {id:4,n:'Top halter con brillo',c:'tops',p:13900,i:['p42','p45','p47'],d:'Tonos tierra con brillo sutil y cuello halter drapeado. Se ve increíble con pantalón ancho.'},
 {id:5,n:'Top halter Limón',c:'tops',p:13900,i:['p43','p47'],d:'Un toque de amarillo y detalles delicados: el top que se roba las miradas.'},
 {id:6,n:'Top blanco cruzado',c:'tops',p:11900,i:['p44','p41'],d:'Básico pero especial: drapeado cruzado y manga corta, para el día o la noche.'},
 {id:9,n:'Blusa de encaje Blanca',c:'tops',p:15900,i:['p57','p60','p63'],d:'Encaje calado con lazos al frente. Romántica con mini negra o con jeans.'},
 {id:10,n:'Chaleco Militar',c:'tops',p:16900,i:['p58','p63'],d:'Chaleco beige con botones dorados. El toque estructurado que eleva cualquier outfit.'},
 {id:12,n:'Top denim con argolla',c:'tops',p:14900,i:['p69','p65','p66'],t:'Favorito',d:'Denim gris lavado con argolla plateada al centro. Perfecto con bermuda denim y botas.'},
 {id:14,n:'Top halter Azul noche',c:'tops',p:12900,i:['p74','p77'],d:'Halter anudado en azul profundo. Se combina con todo tu denim.'},
 {id:15,n:'Blusa satinada Negra',c:'tops',p:16900,i:['p81','p79','p83'],t:'Holidays',d:'Satín negro con escote profundo y caída suave. Para el brindis de Año Nuevo.'},
 {id:17,n:'Top capa Blanco',c:'tops',p:14900,i:['p78','p80'],d:'Cuello alto y capa ligera que se mueve con vos. Soft glam en su máxima expresión.'},
 {id:18,n:'Top halter Nude',c:'tops',p:12900,i:['p84','p82'],d:'Drapeado suave en tono nude. Nude is the new black.'},
 {id:20,n:'Top negro cuadrado',c:'tops',p:10900,i:['p67'],d:'El básico que no puede faltar, escote cuadrado y tela que estiliza.'},
 {id:19,n:'Vestido Terracotta',c:'vestidos',p:24900,i:['p16','p17'],t:'Nuevo',d:'Vestido largo halter con estampado terracotta y argolla dorada. Espalda descubierta.'},
 {id:21,n:'Mini vestido In Green',c:'vestidos',p:21900,i:['p21'],d:'Verde satinado con cuello halter drapeado. Corto, fresco y elegante.'},
 {id:22,n:'Vestido Open Back',c:'vestidos',p:26900,i:['p31','p30'],d:'Largo, blanco y con la espalda completamente abierta. Para un evento inolvidable.'},
 {id:25,n:'Mini White Orchid',c:'vestidos',p:19900,i:['p18'],d:'Mini blanco con textura, ideal con botas blancas.'},
 {id:11,n:'Conjunto Gingham',c:'conjuntos',p:22900,i:['p59','p48'],d:'Top y short en cuadros vichy. Coqueto, cómodo y diferente.'},
 {id:23,n:'Conjunto Golden Hour',c:'conjuntos',p:26900,i:['p22'],d:'Brillo dorado de pies a cabeza: top halter y mini a juego.'},
 {id:24,n:'Conjunto Lace in Motion',c:'conjuntos',p:28900,i:['p32'],d:'Top off-shoulder y falda asimétrica de encaje marfil.'},
 {id:26,n:'Conjunto Off Shoulder',c:'conjuntos',p:24900,i:['p19'],d:'Top de hombros descubiertos y pantalón acampanado crema.'},
 {id:27,n:'Conjunto The Neutral Edit',c:'conjuntos',p:25900,i:['p20'],d:'Top y falda larga en tono neutro con aberturas.'},
 {id:28,n:'Look Holidays Red',c:'conjuntos',p:29900,i:['p02'],t:'Holidays',d:'Top rojo de cuello alto y pantalón efecto cuero color vino.'},
 {id:13,n:'Jeans con costuras',c:'bottoms',p:21900,i:['p68','p72','p73','p75'],d:'Jeans anchos con costuras en contraste y lavado vintage.'},
 {id:16,n:'Mini de lentejuelas',c:'bottoms',p:15900,i:['p82','p84','p83'],t:'After dark',d:'Short de lentejuelas negras. Brilla en cada paso.'},
 {id:29,n:'Pantalón de encaje Negro',c:'bottoms',p:19900,i:['p62','p64','p70','p36'],d:'Encaje negro con flecos, tiro alto y caída amplia. Sheer elegance.'},
 {id:30,n:'Pantalón ancho Holidays',c:'bottoms',p:18900,i:['p03'],d:'Pantalón negro de tiro alto, fluido y elegante.'},
 {id:31,n:'Bikini Limón',c:'bano',p:16900,i:['p07'],d:'Triángulo con argolla dorada y lazos laterales en amarillo mantequilla.'},
 {id:32,n:'Bikini Polka Rosa',c:'bano',p:16900,i:['p09'],d:'Estampado polka en rosa, coqueto y favorecedor.'},
 {id:33,n:'Bikini Cocoa Polka',c:'bano',p:17900,i:['p11'],t:'Favorito',d:'Polka chocolate con ribete celeste. Nos vemos en la playa.'},
 {id:34,n:'Bikini Blanco Hot Summer',c:'bano',p:16900,i:['p05'],d:'Blanco con argolla dorada; combinalo con pareo.'}
];
const byId=id=>P.find(p=>p.id===id);
const EDITS=[
 {k:'burgundy',n:'Burgundy Corset',img:'p49',ids:[1]},
 {k:'corsets',n:'The Corsets Edit',img:'p40',ids:[2,3]},
 {k:'statement',n:'The Statement Piece',img:'p56',ids:[7,8]},
 {k:'afterdark',n:'After Dark',img:'p83',ids:[15,16]},
 {k:'soft',n:'Soft Glam',img:'p80',ids:[17]},
 {k:'terracotta',n:'Terracotta',img:'p17',ids:[19]},
 {k:'top',n:'The Top Edit',img:'p47',ids:[4,5]},
 {k:'double',n:'A Double Take',img:'p63',ids:[9,10]},
 {k:'sheer',n:'Sheer Elegance',img:'p64',ids:[29]},
 {k:'denim',n:'Denim Rebound',img:'p66',ids:[12,20]},
 {k:'basic',n:'Basic Top',img:'p73',ids:[13]},
 {k:'style',n:'Double the Style',img:'p77',ids:[14,13]},
 {k:'gingham',n:'The Gingham Edit',img:'p59',ids:[11]},
 {k:'golden',n:'Golden Hour',img:'p22',ids:[23]},
 {k:'openback',n:'The Open Back',img:'p30',ids:[22]},
 {k:'lace',n:'Lace in Motion',img:'p32',ids:[24]},
 {k:'off',n:'Off Shoulder',img:'p19',ids:[26]},
 {k:'neutral',n:'The Neutral Edit',img:'p20',ids:[27]}
];

/* Aviso */
const toast=m=>{const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove('on'),2400);};

/* Anuncio: duplicar para el loop */
$('#annTrack').innerHTML+=$('#annTrack').innerHTML;

/* Barra */
const hdr=$('header');const onS=()=>hdr.classList.toggle('scrolled',scrollY>20);addEventListener('scroll',onS,{passive:true});onS();

/* Capas (menú, producto, bolsa, pago) */
let lastFocus=null;
function layer(root,opener){
  const api={
    open(){lastFocus=document.activeElement;root.classList.add('open');root.setAttribute('aria-hidden','false');document.documentElement.style.overflow='hidden';opener&&opener.setAttribute('aria-expanded','true');const f=root.querySelector('[data-close].close,[data-close].icon-btn,.close');f&&setTimeout(()=>f.focus({preventScroll:true}),60);},
    close(){if(!root.classList.contains('open'))return;root.classList.remove('open');root.setAttribute('aria-hidden','true');if(!$$('.ov.open,.mnav.open').length)document.documentElement.style.overflow='';opener&&opener.setAttribute('aria-expanded','false');lastFocus&&lastFocus.focus&&lastFocus.focus({preventScroll:true});},
    get isOpen(){return root.classList.contains('open');}
  };
  root.addEventListener('click',e=>{if(e.target.closest('[data-close]'))api.close();});
  return api;
}
const menu=layer($('#mnav'),$('#menuBtn'));
$('#menuBtn').onclick=menu.open;
const pd=layer($('#pdOv'));
const drawer=layer($('#drawer'),$('#bagBtn'));
const co=layer($('#co'));
$('#bagBtn').onclick=()=>{renderBag();drawer.open();};
document.addEventListener('keydown',e=>{if(e.key!=='Escape')return;[co,pd,drawer,menu].find(l=>l.isOpen)?.close();});
addEventListener('resize',()=>{if(innerWidth>860&&menu.isOpen)menu.close();});

/* Portada: tarjetas apiladas */
const HERO=[{i:'p46',id:1},{i:'p54',id:7},{i:'p81',id:15},{i:'p16',id:19}];
const stack=$('#stack'),dots=$('#stackDots');
if(stack){
const cards=HERO.map((h,k)=>{const p=byId(h.id);const c=el('div','card');c.innerHTML='<img src="'+img(h.i)+'" alt="'+p.n+'"'+(k?' loading="lazy"':'')+'><div class="tag"><span>'+p.n+'</span><b>'+fmt(p.p)+'</b></div>';c.onclick=()=>openPd(p.id);stack.insertBefore(c,dots);const d=el('button');d.setAttribute('aria-label','Look '+(k+1));d.onclick=()=>{go(k);restart();};dots.append(d);return c;});
let cur=0,timer;
function go(k){cur=(k+cards.length)%cards.length;cards.forEach((c,j)=>{const pos=(j-cur+cards.length)%cards.length;c.dataset.pos=pos<3?pos:'out';});[...dots.children].forEach((d,j)=>{d.classList.remove('on');void d.offsetWidth;d.classList.toggle('on',j===cur);});}
function restart(){clearInterval(timer);timer=setInterval(()=>{const c=cards[cur];c.dataset.pos='out';setTimeout(()=>go(cur+1),0);},4500);}
go(0);restart();
stack.addEventListener('mouseenter',()=>clearInterval(timer));stack.addEventListener('mouseleave',restart);
let sx=null;stack.addEventListener('touchstart',e=>{sx=e.touches[0].clientX;},{passive:true});
stack.addEventListener('touchend',e=>{if(sx==null)return;const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40){go(cur+(dx<0?1:-1));restart();}sx=null;});
}

/* Edits */
let activeEdit=null;const rail=$('#rail');
if(rail){
EDITS.forEach(ed=>{const b=el('button','edit');b.dataset.k=ed.k;b.innerHTML='<div class="ph"><img src="'+img(ed.img)+'" alt="'+ed.n+'" loading="lazy" draggable="false"></div><div class="meta"><b>'+ed.n+'</b><span>'+ed.ids.length+(ed.ids.length>1?' piezas':' pieza')+'</span></div>';b.onclick=e=>{if(rail._moved){e.preventDefault();return;}location.href='tienda.html?edit='+ed.k;};rail.append(b);});
const step=()=>rail.querySelector('.edit').offsetWidth+18;
$('#railPrev').onclick=()=>rail.scrollBy({left:-step()*2,behavior:'smooth'});
$('#railNext').onclick=()=>rail.scrollBy({left:step()*2,behavior:'smooth'});
let dx0=null,sl0=0;
rail.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;dx0=e.clientX;sl0=rail.scrollLeft;rail._moved=false;});
addEventListener('pointermove',e=>{if(dx0==null)return;const d=e.clientX-dx0;if(Math.abs(d)>5){rail._moved=true;rail.classList.add('drag');}rail.scrollLeft=sl0-d;});
addEventListener('pointerup',()=>{if(dx0==null)return;dx0=null;rail.classList.remove('drag');setTimeout(()=>rail._moved=false,0);});
}

/* Tienda */
let cat='all';
const favs=new Set(JSON.parse(sessionStorage.getItem('fiora-favs')||'[]'));
function renderChips(){
  const c=$('#chips');c.innerHTML='';
  if(activeEdit){const x=el('button','chip edit-chip',activeEdit.n+'  ×');x.onclick=()=>{activeEdit=null;history.replaceState(null,'','tienda.html');renderChips();renderGrid();};c.append(x);}
  [['all','Todo'],...Object.entries(CATS)].forEach(([k,n])=>{const b=el('button','chip'+(cat===k&&!activeEdit?' on':''),n);b.setAttribute('role','tab');b.onclick=()=>{cat=k;activeEdit=null;history.replaceState(null,'',k==='all'?'tienda.html':'tienda.html?cat='+k);renderChips();renderGrid();};c.append(b);});
}
function renderGrid(){
  const g=$('#grid');g.innerHTML='';
  let list=activeEdit?activeEdit.ids.map(byId):P.filter(p=>cat==='all'||p.c===cat);
  const s=$('#sort').value;if(s==='asc')list=[...list].sort((a,b)=>a.p-b.p);if(s==='desc')list=[...list].sort((a,b)=>b.p-a.p);
  if(!list.length){g.append(el('p','empty','No hay piezas aquí por ahora.'));return;}
  list.forEach((p,k)=>g.append(prodCard(p,k)));
}
function prodCard(p,k){
    const d=el('article','prod');d.style.animationDelay=Math.min(k,12)*50+'ms';
    d.innerHTML='<div class="ph" tabindex="0" role="button" aria-label="Ver '+p.n+'"><img class="a" src="'+img(p.i[0])+'" alt="'+p.n+'" loading="lazy">'+(p.i[1]?'<img class="b" src="'+img(p.i[1])+'" alt="" loading="lazy">':'')+(p.t?'<span class="lbl">'+p.t+'</span>':'')+'<div class="quick"><small>Agregar rápido</small><div class="sz">'+SIZES.map(z=>'<button data-z="'+z+'">'+z+'</button>').join('')+'</div></div></div><button class="fav'+(favs.has(p.id)?' on':'')+'" aria-label="Guardar en favoritos"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button><div class="info"><div><b>'+p.n+'</b><span>'+CATS[p.c]+'</span></div><span class="pr">'+fmt(p.p)+'</span></div>';
    d.querySelector('.ph').addEventListener('click',e=>{const z=e.target.closest('[data-z]');if(z){e.stopPropagation();add(p.id,z.dataset.z,1);return;}openPd(p.id);});
    d.querySelector('.ph').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.target.closest('[data-z]'))openPd(p.id);});
    d.querySelector('.info').onclick=()=>openPd(p.id);
    const f=d.querySelector('.fav');f.onclick=()=>{favs.has(p.id)?favs.delete(p.id):favs.add(p.id);f.classList.toggle('on');sessionStorage.setItem('fiora-favs',JSON.stringify([...favs]));toast(favs.has(p.id)?'Guardado en favoritos':'Quitado de favoritos');};
    return d;
}
if($('#grid')){
  const q=new URLSearchParams(location.search);
  if(CATS[q.get('cat')])cat=q.get('cat');
  if(q.get('edit'))activeEdit=EDITS.find(e=>e.k===q.get('edit'))||null;
  $('#sort').onchange=renderGrid;renderChips();renderGrid();
}
if($('#newGrid'))[7,15,19,12].forEach((id,k)=>$('#newGrid').append(prodCard(byId(id),k)));

/* Detalle */
let curP=null,curZ=null,qty=1;
function openPd(id){
  const p=byId(id);curP=p;curZ=null;qty=1;$('#qVal').textContent=1;
  $('#pdCat').textContent=CATS[p.c];$('#pdName').textContent=p.n;$('#pdPrice').textContent=fmt(p.p);$('#pdDesc').textContent=p.d;
  const setImg=k=>{$('#pdImg').src=img(p.i[k]);$('#pdImg').alt=p.n;$$('#pdThumbs button').forEach((b,j)=>b.classList.toggle('on',j===k));};
  const th=$('#pdThumbs');th.innerHTML='';th.style.display=p.i.length>1?'flex':'none';
  p.i.forEach((n,k)=>{const b=el('button');b.setAttribute('aria-label','Foto '+(k+1));b.innerHTML='<img src="'+img(n)+'" alt="">';b.onclick=()=>setImg(k);th.append(b);});
  setImg(0);
  const sz=$('#pdSizes');sz.innerHTML='';SIZES.forEach(z=>{const b=el('button',null,z);b.onclick=()=>{curZ=z;$$('#pdSizes button').forEach(x=>x.classList.toggle('on',x===b));};sz.append(b);});
  const rel=(EDITS.find(e=>e.ids.includes(p.id)&&e.ids.length>1)||{ids:[]}).ids.filter(x=>x!==p.id).map(byId);
  const more=rel.length?rel:P.filter(x=>x.c===p.c&&x.id!==p.id).slice(0,3);
  const pr=$('#pdPair');pr.innerHTML='';if(more.length){pr.append(el('div','opt','Combinalo con'));const r=el('div','pair-row');more.slice(0,3).forEach(m=>{const b=el('button');b.innerHTML='<img src="'+img(m.i[0])+'" alt="">'+m.n;b.onclick=()=>{openPd(m.id);$('.pd-body').scrollTop=0;};r.append(b);});pr.append(r);}
  $('.pd-body').scrollTop=0;
  if(!pd.isOpen)pd.open();
}
$('#qMinus').onclick=()=>{qty=Math.max(1,qty-1);$('#qVal').textContent=qty;};
$('#qPlus').onclick=()=>{qty=Math.min(9,qty+1);$('#qVal').textContent=qty;};
$('#pdAdd').onclick=()=>{if(!curZ){const s=$('#pdSizes');s.classList.remove('shake');void s.offsetWidth;s.classList.add('shake');toast('Elegí una talla');return;}add(curP.id,curZ,qty);pd.close();setTimeout(()=>{renderBag();drawer.open();},350);};
/* Lupa */
const pm=$('#pdMain');
pm.addEventListener('click',e=>{pm.classList.toggle('zoom');move(e);});
pm.addEventListener('mousemove',move);pm.addEventListener('mouseleave',()=>pm.classList.remove('zoom'));
function move(e){const r=pm.getBoundingClientRect();$('#pdImg').style.transformOrigin=((e.clientX-r.left)/r.width*100)+'% '+((e.clientY-r.top)/r.height*100)+'%';}

/* Bolsa */
const KEY='fiora-bolsa';
let bag=JSON.parse(sessionStorage.getItem(KEY)||'[]');
const save=()=>{sessionStorage.setItem(KEY,JSON.stringify(bag));const n=bag.reduce((t,i)=>t+i.q,0),c=$('#bagCount');c.textContent=n;c.classList.toggle('on',n>0);c.classList.remove('pop');void c.offsetWidth;c.classList.add('pop');};
function add(id,z,q){const key=id+'-'+z;const f=bag.find(i=>i.k===key);if(f)f.q+=q;else bag.push({k:key,id,z,q});save();const p=byId(id);toast((p?p.n:'Gift card')+' · '+z+' agregado a la bolsa');}
const lineP=i=>i.id==='gift'?i.amt:byId(i.id).p;
const subtotal=()=>bag.reduce((t,i)=>t+lineP(i)*i.q,0);
function renderBag(){
  const box=$('#drItems');box.innerHTML='';const sub=subtotal();
  const sh=$('#ship');const falta=FREE-sub;sh.innerHTML=(falta>0?'Te faltan <b>'+fmt(falta)+'</b> para envío gratis':'<b>¡Tenés envío gratis!</b>')+'<div class="track"><i></i></div>';
  requestAnimationFrame(()=>sh.querySelector('i').style.width=Math.min(100,sub/FREE*100)+'%');
  $('#drFoot').style.display=bag.length?'block':'none';sh.style.display=bag.length?'block':'none';
  if(!bag.length){box.innerHTML='<div class="dr-empty"><b>Tu bolsa está vacía</b>Encontrá tu próximo look favorito.<br><br><a class="btn btn-line" href="tienda.html">Ir a la tienda</a></div>';return;}
  bag.forEach(i=>{
    const r=el('div','it');const g=i.id==='gift';const p=g?null:byId(i.id);
    r.innerHTML=(g?'<div class="gthumb">GIFT</div>':'<img src="'+img(p.i[0])+'" alt="">')+'<div><b>'+(g?'Gift card digital':p.n)+'</b><span>'+(g?'Monto '+fmt(i.amt):'Talla '+i.z)+'</span><div class="q"><button data-a="-" aria-label="Menos">−</button><span>'+i.q+'</span><button data-a="+" aria-label="Más">+</button></div><button class="rm" data-a="x">Quitar</button></div><div class="pr">'+fmt(lineP(i)*i.q)+'</div>';
    r.onclick=e=>{const a=e.target.closest('[data-a]');if(!a)return;const v=a.dataset.a;if(v==='+')i.q=Math.min(9,i.q+1);if(v==='-')i.q=Math.max(1,i.q-1);if(v==='x')bag=bag.filter(x=>x!==i);save();renderBag();};
    box.append(r);
  });
  $('#drTot').textContent=fmt(sub);
}
save();$('#bagCount').classList.remove('pop');

/* Finalizar (muestra) */
$('#checkout').onclick=()=>{
  const sub=subtotal(),free=sub>=FREE;const b=$('#coBox');b.innerHTML='';
  const x=el('button','close','×');x.setAttribute('data-close','');x.setAttribute('aria-label','Cerrar');
  b.append(x,el('span','eyebrow','Finalizar compra'),el('h3',null,'Tu pedido'));
  bag.forEach(i=>{const r=el('div','row');r.append(el('span',null,i.q+' × '+(i.id==='gift'?'Gift card':byId(i.id).n+' ('+i.z+')')),el('span',null,fmt(lineP(i)*i.q)));b.append(r);});
  b.append(el('div','opt','Envío'));
  const opts=free?[['Envío gratis',0],['Retiro (coordinar por Instagram)',0]]:[['Envío a todo Costa Rica',3000],['Retiro (coordinar por Instagram)',0]];
  let cost=opts[0][1];const tt=el('div','tt');const upd=()=>{tt.innerHTML='<span>Total</span><b>'+fmt(sub+cost)+'</b>';};
  opts.forEach((o,k)=>{const l=el('label');const r=el('input');r.type='radio';r.name='env';r.checked=!k;r.onchange=()=>{cost=o[1];upd();};l.append(r,el('span',null,o[0]),el('b',null,o[1]?fmt(o[1]):'Gratis'));b.append(l);});
  upd();b.append(el('div','opt','Pago'),el('p',null,'SINPE Móvil o transferencia. Al confirmar te mostramos el número y tu pedido sale cuando recibimos el comprobante.'),tt);
  const go=el('button','btn btn-wine','Realizar el pedido');
  go.onclick=()=>{b.innerHTML='';b.append(x,el('span','eyebrow','Pedido de muestra'),el('h3',null,'¡Gracias por tu compra!'),el('p',null,'En la tienda real aquí verías tu número de pedido y el número de SINPE para pagar. Te escribiríamos por Instagram para coordinar la entrega.'));const k=el('button','btn btn-wine','Seguir comprando');k.setAttribute('data-close','');b.append(k);bag=[];save();renderBag();};
  b.append(go,el('p','demo','Esto es una muestra: en la tienda real se piden nombre, dirección y teléfono, y a la tienda le llega el pedido.'));
  drawer.close();setTimeout(co.open,300);
};
$('#viaIg').onclick=async()=>{
  const txt='Hola Fiora! Quiero pedir:\n'+bag.map(i=>'- '+i.q+' × '+(i.id==='gift'?'Gift card '+fmt(i.amt):byId(i.id).n+' talla '+i.z)).join('\n')+'\nTotal: '+fmt(subtotal());
  try{await navigator.clipboard.writeText(txt);toast('Pedido copiado: pegalo en el chat');}catch(e){}
  setTimeout(()=>window.open('https://ig.me/m/fiorapetite','_blank','noopener'),700);
};

/* Shop the look */
const LOOKS=[
 {n:'Tonos tierra',img:'p47',spots:[[28,38,4],[72,36,5]]},
 {n:'A Double Take',img:'p63',spots:[[30,42,9],[70,42,10]]},
 {n:'After Dark',img:'p83',spots:[[30,40,15],[72,56,16]]}
];
const lp=$('#lookPh'),lt=$('#lookTabs'),ll=$('#lookList');let li=0;
if(lp){
LOOKS.forEach((L,k)=>{const im=el('img');im.src=img(L.img);im.alt='Look '+L.n;im.loading='lazy';lp.append(im);L.el=im;L.dots=L.spots.map(([x,y,id])=>{const d=el('button','dot off','+');d.style.left=x+'%';d.style.top=y+'%';d.setAttribute('aria-label','Ver '+byId(id).n);d.onclick=()=>openPd(id);d.onmouseenter=()=>hl(id,true);d.onmouseleave=()=>hl(id,false);lp.append(d);return d;});const t=el('button','chip',L.n);t.onclick=()=>showLook(k);lt.append(t);});
function hl(id,on){$$('.li').forEach(x=>x.classList.toggle('hl',on&&+x.dataset.id===id));}
function showLook(k){li=k;LOOKS.forEach((L,j)=>{L.el.classList.toggle('on',j===k);L.dots.forEach(d=>d.classList.toggle('off',j!==k));});[...lt.children].forEach((t,j)=>t.classList.toggle('on',j===k));ll.innerHTML='';
  LOOKS[k].spots.forEach(s=>{const p=byId(s[2]);const b=el('button','li');b.dataset.id=p.id;b.innerHTML='<img src="'+img(p.i[0])+'" alt=""><div><b>'+p.n+'</b><span>'+fmt(p.p)+'</span></div><span class="go">Ver</span>';b.onclick=()=>openPd(p.id);ll.append(b);});
  const tot=LOOKS[k].spots.reduce((t,s)=>t+byId(s[2]).p,0);const all=el('button','btn btn-wine','Ver piezas · '+fmt(tot));all.style.marginTop='8px';all.onclick=()=>openPd(LOOKS[k].spots[0][2]);ll.append(all);}
showLook(0);
}

/* Verano */
if($('#minis')){
const sw=P.filter(p=>p.c==='bano');
sw.forEach(p=>{const b=el('button');b.setAttribute('aria-label',p.n);b.innerHTML='<img src="'+img(p.i[0])+'" alt="'+p.n+'" loading="lazy">';b.onclick=()=>openPd(p.id);$('#minis').append(b);});
}

/* Gift card */
if($('#amts')){
let gAmt=25000;
[10000,25000,50000].forEach(a=>{const b=el('button','chip'+(a===gAmt?' on':''),fmt(a));b.onclick=()=>{gAmt=a;$$('#amts .chip').forEach(x=>x.classList.toggle('on',x===b));const g=$('#gAmt');g.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:400,easing:'ease-out'});g.textContent=fmt(a);};$('#amts').append(b);});
$('#addGift').onclick=()=>{const key='gift-'+gAmt;const f=bag.find(i=>i.k===key);if(f)f.q++;else bag.push({k:key,id:'gift',z:fmt(gAmt),amt:gAmt,q:1});save();toast('Gift card de '+fmt(gAmt)+' agregada');};
const gc=$('#gcard');
if(matchMedia('(hover:hover)').matches){gc.parentElement.addEventListener('mousemove',e=>{const r=gc.getBoundingClientRect();const x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;gc.style.transform='perspective(900px) rotateY('+(x*18)+'deg) rotateX('+(-y*14)+'deg)';gc.style.setProperty('--sx',(x*120)+'%');});gc.parentElement.addEventListener('mouseleave',()=>{gc.style.transform='';});}
}

/* Instagram */
if($('#igGrid'))['p55','p69','p39','p65','p79','p22'].forEach(n=>{const a=el('a');a.href='https://www.instagram.com/fiorapetite/';a.target='_blank';a.rel='noopener';a.setAttribute('aria-label','Ver en Instagram');a.innerHTML='<img src="'+img(n)+'" alt="" loading="lazy">';$('#igGrid').append(a);});

/* Apariciones */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}}),{threshold:.12,rootMargin:'0px 0px -40px 0px'});
$$('.rv').forEach(x=>io.observe(x));
})();
