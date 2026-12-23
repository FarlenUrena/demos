/* Festilicious · efectos del sitio (todas las páginas).
   Barra de vidrio, portada con fotos que se funden, cinta, apariciones con desenfoque,
   detalle del servicio que se abre desde la tarjeta, galería en grande y "Arma tu evento". */
(function () {
  'use strict';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };

  /* Fotos e información extra de cada servicio (en WordPress sale de cada servicio) */
  const EXTRA = {
    'Arco orgánico': { fotos: ['img/evento-fb8.jpg', 'img/evento-fb3.jpg', 'img/evento-p10.jpg', 'img/evento-fb1.jpg'], incluye: ['Globos en la paleta de tu evento', 'Letrero con el nombre del festejado', 'Montaje y retiro'] },
    'Globo personalizado': { fotos: ['img/evento-fb6.jpg', 'img/evento-fb4.jpg', 'img/evento-p07.jpg'], incluye: ['Nombre, número o personaje', 'Colores a tu gusto', 'Listo para la foto'] },
    'Mesa de dulces': { fotos: ['img/mesa-dulces.jpg', 'img/evento-p06.jpg'], incluye: ['Dulces, postres y bocadillos', 'Decoración de la mesa', 'Montaje y retiro'] },
    'Mesa temática': { fotos: ['img/evento-p06.jpg', 'img/evento-fb4.jpg', 'img/evento-fb6.jpg'], incluye: ['Con el personaje favorito', 'Mesa, fondo y globos combinados', 'Montaje y retiro'] },
    'Barra FestiSnacks': { fotos: ['img/barra-snacks.jpg'], incluye: ['Fresas con crema, esquites y más', 'Barra decorada', 'Atención durante el evento'] }
  };

  /* ---------- Barra de vidrio ---------- */
  const cab = $('.cab');
  const onScroll = () => cab && cab.classList.toggle('scrolled', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- Portada con fotos que se funden ---------- */
  const hero = $('.hero[data-slides]');
  if (hero) {
    const srcs = hero.dataset.slides.split(',').map(s => s.trim()).filter(Boolean);
    const box = el('div', 'hslides'); box.setAttribute('aria-hidden', 'true');
    srcs.forEach((s, i) => { const d = el('div', 'hslide' + (i ? '' : ' on')); const im = new Image(); im.src = s; im.alt = ''; d.append(im); box.append(d); });
    hero.prepend(box); hero.classList.add('has-slides');
    if (!reduce && srcs.length > 1) {
      const dots = el('div', 'hdots'); let cur = 0, t;
      const go = i => {
        box.children[cur].classList.remove('on'); dots.children[cur].classList.remove('on');
        cur = i; box.children[cur].classList.add('on');
        const d = dots.children[cur]; void d.offsetWidth; d.classList.add('on');
        clearTimeout(t); t = setTimeout(() => go((cur + 1) % srcs.length), 5500);
      };
      srcs.forEach((s, i) => { const b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Foto ' + (i + 1)); b.onclick = () => go(i); dots.append(b); });
      hero.append(dots); go(0);
    }
  }

  /* ---------- Aparición con desenfoque ---------- */
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12, rootMargin: '0px 0px -40px 0px' });
    $$('main .tit, main .tit-fila, .prod, .circ a, .conf > div, .gal img, .paq, .ban, .dos > *, main details, .pasos > div, .valores > div, .tarjeta, .form, .lado, .cta .w').forEach(x => {
      const sibs = [...x.parentElement.children];
      x.style.transitionDelay = Math.min(sibs.indexOf(x), 6) * 70 + 'ms';
      x.classList.add('rv'); io.observe(x);
    });
  }

  /* ---------- Detalle del servicio ---------- */
  const ov = el('div', 'fx-ov'); ov.setAttribute('aria-hidden', 'true');
  ov.innerHTML = '<div class="fx-bg" data-x></div><div class="fx-panel" role="dialog" aria-modal="true" aria-labelledby="fxT"><button class="fx-x" type="button" data-x aria-label="Cerrar">×</button><div class="fx-img"><img alt=""><div class="fx-thumbs"></div></div><div class="fx-info"><p class="etq">Festilicious</p><h3 id="fxT"></h3><p class="suave fx-sub"></p><p class="desde"></p><ul class="checks"></ul><div class="bots"></div></div></div>';
  document.body.append(ov);
  const oImg = $('.fx-img > img', ov);
  let fromEl = null;
  function fly(a, b, src, back) {
    if (reduce || !a || !b) return Promise.resolve();
    const r1 = a.getBoundingClientRect(), r2 = b.getBoundingClientRect();
    const f = el('img', 'fx-fly'); f.src = src; f.alt = '';
    Object.assign(f.style, { left: r1.left + 'px', top: r1.top + 'px', width: r1.width + 'px', height: r1.height + 'px' });
    document.body.append(f); b.style.visibility = 'hidden';
    return f.animate([{ transform: 'none' }, { transform: `translate(${r2.left - r1.left}px,${r2.top - r1.top}px)`, width: r2.width + 'px', height: r2.height + 'px' }], { duration: back ? 480 : 650, easing: 'cubic-bezier(.22,.8,.24,1)', fill: 'forwards' })
      .finished.then(() => { b.style.visibility = ''; f.remove(); });
  }
  function openService(card) {
    const name = ($('h3', card) || {}).textContent || '';
    const img = $('img', card), x = EXTRA[name] || {};
    const fotos = [img.getAttribute('src'), ...(x.fotos || [])].filter((s, i, a) => s && a.indexOf(s) === i);
    $('#fxT', ov).textContent = name;
    $('.fx-sub', ov).textContent = ($('.suave', card) || {}).textContent || '';
    $('.desde', ov).textContent = ($('.desde', card) || {}).textContent || '';
    const ul = $('.checks', ov); ul.textContent = ''; (x.incluye || []).forEach(t => ul.append(el('li', null, t)));
    const bots = $('.bots', ov); bots.textContent = '';
    const cot = el('a', 'btn', 'Cotizar este servicio'); cot.href = ($('a.btn', card) || {}).href || 'cotizar.html'; bots.append(cot);
    const wa = el('a', 'btn borde', 'Escribir por WhatsApp'); wa.href = 'https://wa.me/?text=' + encodeURIComponent('Hola Festilicious, quiero cotizar: ' + name); wa.target = '_blank'; wa.rel = 'noopener'; bots.append(wa);
    oImg.src = fotos[0]; oImg.alt = name;
    const th = $('.fx-thumbs', ov); th.textContent = '';
    if (fotos.length > 1) fotos.forEach((s, i) => { const b = el('button', i ? '' : 'on'); b.type = 'button'; b.setAttribute('aria-label', 'Foto ' + (i + 1)); const im = el('img'); im.src = s; im.alt = ''; b.append(im); b.onclick = e => { e.stopPropagation(); $$('button', th).forEach(z => z.classList.toggle('on', z === b)); swap(s); }; th.append(b); });
    fromEl = img;
    ov.classList.add('open'); ov.setAttribute('aria-hidden', 'false'); document.documentElement.style.overflow = 'hidden';
    requestAnimationFrame(() => fly(img, oImg, fotos[0]));
    setTimeout(() => $('.fx-x', ov).focus({ preventScroll: true }), 60);
  }
  function swap(s) {
    if (reduce) { oImg.src = s; return; }
    oImg.animate([{ opacity: 1, filter: 'blur(0)' }, { opacity: 0, filter: 'blur(8px)' }], { duration: 200 }).finished.then(() => { oImg.src = s; oImg.animate([{ opacity: 0, filter: 'blur(8px)' }, { opacity: 1, filter: 'blur(0)' }], { duration: 360 }); });
  }
  function closeService() {
    if (!ov.classList.contains('open')) return;
    if (fromEl && fromEl.isConnected) fly(oImg, fromEl, oImg.src, true);
    ov.classList.remove('open'); ov.setAttribute('aria-hidden', 'true'); document.documentElement.style.overflow = '';
  }
  ov.addEventListener('click', e => { if (e.target.closest('[data-x]')) closeService(); });
  $$('.prod').forEach(card => {
    const img = $('img', card), h = $('h3', card);
    [img, h].forEach(t => { if (!t) return; t.style.cursor = 'pointer'; t.addEventListener('click', () => openService(card)); });
    if (img) { img.tabIndex = 0; img.setAttribute('role', 'button'); img.setAttribute('aria-label', 'Ver ' + (h ? h.textContent : 'servicio')); img.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openService(card); } }); }
  });

  /* ---------- Galería en grande ---------- */
  const figs = $$('.gal img');
  let lb = null, li = 0;
  if (figs.length) {
    lb = el('div', 'fx-lb'); lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Galería');
    lb.innerHTML = '<img alt=""><button class="x" type="button" aria-label="Cerrar">×</button><button class="p" type="button" aria-label="Anterior">‹</button><button class="n" type="button" aria-label="Siguiente">›</button><span class="cnt"></span>';
    document.body.append(lb);
    const big = $('img', lb), cnt = $('.cnt', lb);
    const show = (i, now) => {
      li = (i + figs.length) % figs.length; cnt.textContent = (li + 1) + ' / ' + figs.length;
      if (now || reduce) { big.src = figs[li].src; big.classList.remove('fade'); return; }
      big.classList.add('fade'); setTimeout(() => { big.src = figs[li].src; big.onload = () => big.classList.remove('fade'); }, 220);
    };
    figs.forEach((im, i) => { im.tabIndex = 0; im.setAttribute('role', 'button'); im.setAttribute('aria-label', 'Ver foto ' + (i + 1)); const open = () => { show(i, true); lb.classList.add('open'); document.documentElement.style.overflow = 'hidden'; $('.x', lb).focus({ preventScroll: true }); }; im.addEventListener('click', open); im.addEventListener('keydown', e => { if (e.key === 'Enter') open(); }); });
    const close = () => { lb.classList.remove('open'); document.documentElement.style.overflow = ''; };
    lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('x')) close(); else if (e.target.classList.contains('p')) show(li - 1); else if (e.target.classList.contains('n')) show(li + 1); });
    lb.close = close; lb.show = show;
  }

  /* ---------- Arma tu evento ---------- */
  $$('.arma .spot').forEach(sp => {
    const name = sp.dataset.s, card = $$('.prod').find(c => ($('h3', c) || {}).textContent === name);
    const tip = el('span', 'spot-tip'); tip.append(el('b', null, name), ' · ver'); tip.style.left = sp.style.left; tip.style.top = sp.style.top; sp.parentElement.append(tip);
    sp.setAttribute('aria-label', 'Ver ' + name);
    const on = v => tip.classList.toggle('on', v);
    ['mouseenter', 'focus'].forEach(ev => sp.addEventListener(ev, () => on(true)));
    ['mouseleave', 'blur'].forEach(ev => sp.addEventListener(ev, () => on(false)));
    sp.addEventListener('click', () => { on(false); card ? openService(card) : (location.href = 'servicios.html'); });
  });
  $$('.arma-lista li[data-s]').forEach(li2 => li2.addEventListener('click', () => { const sp = $('.arma .spot[data-s="' + li2.dataset.s + '"]'); sp && sp.click(); }));

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') { closeService(); lb && lb.close(); }
    if (lb && lb.classList.contains('open')) { if (e.key === 'ArrowLeft') lb.show(li - 1); if (e.key === 'ArrowRight') lb.show(li + 1); }
  });
})();
