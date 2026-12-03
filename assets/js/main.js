/* みとうメディカル — interactions (no dependencies) */
(() => {
  const doc = document.documentElement;
  doc.classList.remove('no-js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- header height (fixed menu never hides content) ---------- */
  const header = document.querySelector('.site-header');
  const setHdr = () => doc.style.setProperty('--hdr', header.querySelector('.hdr-in').offsetHeight + 'px');
  setHdr();
  addEventListener('resize', setHdr, { passive: true });

  /* ---------- mobile menu ---------- */
  const menuBtn = document.querySelector('.menu-btn');
  const closeMenu = () => { document.body.classList.remove('nav-open'); menuBtn?.setAttribute('aria-expanded', 'false'); };
  menuBtn?.addEventListener('click', () => {
    const open = menuBtn.getAttribute('aria-expanded') !== 'true';
    menuBtn.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('nav-open', open);
  });
  document.querySelectorAll('.site-nav a').forEach(a => a.addEventListener('click', closeMenu));
  addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('nav-open')) { closeMenu(); menuBtn.focus(); } });

  /* ---------- reveal on scroll ---------- */
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      const el = en.target;
      if (el.classList.contains('reveal-stagger')) {
        [...el.children].forEach((c, i) => { c.style.transitionDelay = Math.min(i * 70, 560) + 'ms'; });
        setTimeout(() => [...el.children].forEach(c => { c.style.transitionDelay = ''; }), 1600);
      }
      el.classList.add('in');
      io.unobserve(el);
    }), { rootMargin: '0px 0px -6% 0px', threshold: .05 });
    document.querySelectorAll('.reveal, .reveal-stagger').forEach(el => io.observe(el));
  } else {
    document.querySelectorAll('.reveal, .reveal-stagger').forEach(el => el.classList.add('in'));
  }

  /* ---------- Entrance: tiles fall from above and settle ---------- */
  const onView = (el, fn, margin = '0px 0px -10% 0px') => {
    if (!('IntersectionObserver' in window)) { fn(); return; }
    const o = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { o.disconnect(); fn(); } }, { rootMargin: margin, threshold: .15 });
    o.observe(el);
  };
  document.querySelectorAll('[data-anim="drop"]').forEach(box => {
    if (reduce) return;
    const kids = [...box.children];
    box.classList.add('drop-ready');
    onView(box, () => {
      kids.forEach((k, i) => {
        k.style.animationDelay = (i * 90) + 'ms';
        k.classList.add('drop-in');
        k.addEventListener('animationend', () => { k.classList.remove('drop-in'); k.style.animationDelay = ''; }, { once: true });
      });
      box.classList.remove('drop-ready');
    });
  });

  /* ---------- Entrance: cards gather like a deck in the centre, fan open, then deal to their places ---------- */
  document.querySelectorAll('[data-anim="deal"]').forEach(box => {
    if (reduce) return;
    const kids = [...box.children];
    box.classList.add('deal-ready');
    onView(box, () => {
      const bb = box.getBoundingClientRect();
      const cx = bb.left + bb.width / 2, cy = bb.top + bb.height / 2;
      const n = kids.length, mid = (n - 1) / 2;
      const deck = kids.map((k, i) => {
        const r = k.getBoundingClientRect();
        const s = Math.min(1, 240 / r.width, 300 / r.height);       // shrink to a playing-card size
        return { k, dx: cx - (r.left + r.width / 2), dy: cy - (r.top + r.height / 2), s, i };
      });
      // 1) stacked deck in the centre
      deck.forEach(({ k, dx, dy, s, i }) => {
        k.style.transition = 'none';
        k.style.zIndex = String(10 + n - i);
        k.style.transformOrigin = '50% 100%';
        k.style.transform = `translate(${dx}px, ${dy + 40}px) scale(${s * .9}) rotate(0deg)`;
        k.style.opacity = '0';
      });
      box.classList.remove('deal-ready');
      requestAnimationFrame(() => requestAnimationFrame(() => {
        // 2) the deck appears and fans open like playing cards
        deck.forEach(({ k, dx, dy, s, i }) => {
          k.style.transition = 'transform .6s cubic-bezier(.2,.8,.2,1), opacity .35s ease';
          k.style.opacity = '1';
          k.style.transform = `translate(${dx}px, ${dy}px) scale(${s}) rotate(${(i - mid) * 9}deg)`;
        });
        // 3) each card is dealt to its place
        setTimeout(() => {
          deck.forEach(({ k, i }) => {
            setTimeout(() => {
              k.style.transition = 'transform .9s cubic-bezier(.22,1,.36,1), box-shadow .55s ease';
              k.style.transform = 'none';
              setTimeout(() => { k.style.transition = ''; k.style.transform = ''; k.style.zIndex = ''; k.style.transformOrigin = ''; k.style.opacity = ''; }, 950);
            }, i * 130);
          });
        }, 850);
      }));
    }, '0px 0px -20% 0px');
  });

  /* ---------- News cards: float gently for about 3 seconds ---------- */
  document.querySelectorAll('[data-anim="float"]').forEach(box => {
    if (reduce) return;
    onView(box, () => setTimeout(() => {
      [...box.children].forEach((k, i) => {
        const inner = k.querySelector('.card-media, .card-text') ? k : k;
        inner.style.animationDelay = (i * 160) + 'ms';
        inner.classList.add('floaty');
        setTimeout(() => { inner.classList.remove('floaty'); inner.style.animationDelay = ''; }, 3200 + i * 160);
      });
    }, 700));
  });

  /* ---------- Founder card: "pikon pikon" hops while it is on screen ---------- */
  document.querySelectorAll('.pikon').forEach(el => {
    if (reduce) return;
    let timer = null;
    const hop = () => { el.classList.remove('hop'); void el.offsetWidth; el.classList.add('hop'); };
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting && !timer) { setTimeout(hop, 500); timer = setInterval(hop, 4000); }
      else if (!e.isIntersecting && timer) { clearInterval(timer); timer = null; }
    }), { threshold: .4 });
    io.observe(el);
    el.addEventListener('animationend', () => el.classList.remove('hop'));
  });

  /* ---------- YouTube facade (loads only on click) ---------- */
  const bindYt = scope => scope.querySelectorAll('.yt:not([data-bound])').forEach(b => {
    b.dataset.bound = '1';
    b.addEventListener('click', () => {
      const f = document.createElement('iframe');
      f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.id}?autoplay=1&rel=0`;
      f.title = b.dataset.title || '動画';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      b.replaceChildren(f);
    }, { once: true });
  });
  bindYt(document);

  /* ---------- timeline tabs ---------- */
  document.querySelectorAll('[data-tabs]').forEach(tabs => {
    const btns = [...tabs.querySelectorAll('[role="tab"]')];
    const show = btn => {
      btns.forEach(b => {
        const on = b === btn;
        b.setAttribute('aria-selected', String(on));
        b.tabIndex = on ? 0 : -1;
        document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
      });
    };
    btns.forEach((b, i) => {
      b.addEventListener('click', () => show(b));
      b.addEventListener('keydown', e => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        const n = btns[(i + d + btns.length) % btns.length];
        show(n); n.focus();
      });
    });
  });

  /* =========================================================
     Card modal: open / swipe left-right / swipe down to close
     ========================================================= */
  const cards = [...document.querySelectorAll('[data-card]')];
  if (!cards.length) return;

  const icon = {
    x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    l: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
    r: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
  };
  const modal = document.createElement('div');
  modal.className = 'modal';
  modal.hidden = true;
  modal.innerHTML = `
    <div class="modal-backdrop" data-close></div>
    <button class="modal-nav prev" type="button" aria-label="前のカード">${icon.l}</button>
    <button class="modal-nav next" type="button" aria-label="次のカード">${icon.r}</button>
    <article class="sheet" role="dialog" aria-modal="true" aria-labelledby="sheet-title" tabindex="-1">
      <span class="grab" aria-hidden="true"></span>
      <button class="sheet-close" type="button" aria-label="閉じる">${icon.x}</button>
      <div class="sheet-scroll">
        <figure class="sheet-media"><img alt=""></figure>
        <div class="sheet-body"></div>
        <div class="sheet-foot"><button type="button" data-close>閉じる</button></div>
      </div>
    </article>
    <p class="modal-count" aria-live="polite"></p>`;
  document.body.appendChild(modal);

  const sheet = modal.querySelector('.sheet');
  const scroller = modal.querySelector('.sheet-scroll');
  const media = modal.querySelector('.sheet-media img');
  const body = modal.querySelector('.sheet-body');
  const backdrop = modal.querySelector('.modal-backdrop');
  const prevBtn = modal.querySelector('.prev');
  const nextBtn = modal.querySelector('.next');
  const counter = modal.querySelector('.modal-count');
  const closeBtn = modal.querySelector('.sheet-close');
  const EASE = 'cubic-bezier(.22,.61,.36,1)';
  const DUR = reduce ? 1 : 520;

  let group = [], idx = 0, current = null, savedY = 0, busy = false;

  const groupOf = card => {
    const g = card.closest('[data-group]');
    return g ? [...g.querySelectorAll('[data-card]')] : [card];
  };

  const render = card => {
    current = card;
    const img = card.querySelector('.card-media img') || (card.dataset.img ? { src: card.dataset.img, alt: card.dataset.alt || '', style: {} } : null);
    const detail = card.querySelector('.card-detail');
    sheet.classList.toggle('no-media', !img);
    sheet.classList.toggle('portrait', card.classList.contains('card--portrait'));
    if (img) {
      media.src = img.currentSrc || img.src;
      media.alt = img.alt || '';
      media.style.objectPosition = img.style.objectPosition || '';
      media.style.objectFit = card.classList.contains('card--contain') ? 'contain' : '';
      media.style.padding = card.classList.contains('card--contain') ? '6% 10%' : '';
      media.style.background = card.classList.contains('card--contain') ? '#fff' : '';
    } else {
      media.removeAttribute('src');
    }
    body.innerHTML = detail ? detail.innerHTML : '';
    bindYt(body);
    const h = body.querySelector('h2');
    if (h) h.id = 'sheet-title';
    scroller.scrollTop = 0;
    prevBtn.disabled = nextBtn.disabled = group.length < 2;
    counter.textContent = group.length > 1 ? `${idx + 1} / ${group.length}` : '';
  };

  const lockScroll = () => {
    savedY = scrollY;
    const sbw = innerWidth - doc.clientWidth;
    Object.assign(document.body.style, { position: 'fixed', top: `-${savedY}px`, left: '0', right: '0', paddingRight: sbw ? sbw + 'px' : '' });
  };
  const unlockScroll = () => {
    Object.assign(document.body.style, { position: '', top: '', left: '', right: '', paddingRight: '' });
    const prev = doc.style.scrollBehavior;
    doc.style.scrollBehavior = 'auto';
    scrollTo(0, savedY);           // return to the exact previous position
    doc.style.scrollBehavior = prev;
  };

  const flipFrom = card => {
    const a = card.getBoundingClientRect();
    const b = sheet.getBoundingClientRect();
    const sx = a.width / b.width, sy = a.height / b.height;
    const dx = a.left + a.width / 2 - (b.left + b.width / 2);
    const dy = a.top + a.height / 2 - (b.top + b.height / 2);
    return `translate(${dx}px, ${dy}px) scale(${Math.max(sx, .2)}, ${Math.max(sy, .15)})`;
  };

  const open = card => {
    if (busy) return;
    group = groupOf(card);
    idx = group.indexOf(card);
    lockScroll();
    modal.hidden = false;
    render(card);
    sheet.style.transition = 'none';
    sheet.style.opacity = '0';
    sheet.style.transform = reduce ? 'none' : flipFrom(card);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      modal.classList.add('open');
      sheet.style.transition = `transform ${DUR}ms ${EASE}, opacity ${DUR * .6}ms ${EASE}`;
      sheet.style.transform = 'none';
      sheet.style.opacity = '1';
    }));
    sheet.focus({ preventScroll: true });
  };

  const close = () => {
    if (busy || modal.hidden) return;
    busy = true;
    const card = current;
    unlockScroll();
    modal.classList.remove('open');
    backdrop.style.opacity = '';
    sheet.style.transition = `transform ${DUR * .85}ms ${EASE}, opacity ${DUR * .7}ms ${EASE}`;
    sheet.style.transform = reduce ? 'none' : flipFrom(card);
    sheet.style.opacity = '0';
    setTimeout(() => {
      modal.hidden = true;
      sheet.style.transform = '';
      body.innerHTML = '';   // stops any playing video
      busy = false;
      card.focus({ preventScroll: true });
    }, reduce ? 10 : DUR * .85);
  };

  const go = (dir, fromX = 0) => {
    if (busy || group.length < 2) { snap(); return; }
    const n = (idx + dir + group.length) % group.length;   // loops: never stuck at the ends
    busy = true;
    const w = sheet.offsetWidth;
    sheet.style.transition = `transform ${reduce ? 1 : 260}ms ${EASE}, opacity ${reduce ? 1 : 260}ms ${EASE}`;
    sheet.style.transform = `translateX(${-dir * Math.max(w * .6, Math.abs(fromX) + 60)}px)`;
    sheet.style.opacity = '0';
    setTimeout(() => {
      idx = n;
      render(group[idx]);
      sheet.style.transition = 'none';
      sheet.style.transform = `translateX(${dir * w * .35}px)`;
      requestAnimationFrame(() => requestAnimationFrame(() => {
        sheet.style.transition = `transform ${reduce ? 1 : 420}ms ${EASE}, opacity ${reduce ? 1 : 360}ms ${EASE}`;
        sheet.style.transform = 'none';
        sheet.style.opacity = '1';
        setTimeout(() => { busy = false; }, reduce ? 5 : 420);
      }));
    }, reduce ? 5 : 250);
  };

  const snap = () => {
    sheet.style.transition = `transform 380ms ${EASE}, opacity 300ms ${EASE}`;
    sheet.style.transform = 'none';
    sheet.style.opacity = '1';
    backdrop.style.transition = 'opacity .3s';
    backdrop.style.opacity = '';
  };

  /* open triggers: whole card is clickable */
  cards.forEach(card => {
    card.tabIndex = 0;
    card.setAttribute('role', 'button');
    card.setAttribute('aria-haspopup', 'dialog');
    card.addEventListener('click', e => { if (!e.target.closest('a')) open(card); });
    card.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(card); } });
  });

  /* close: × on photo, outside click, footer button */
  closeBtn.addEventListener('click', close);
  modal.addEventListener('click', e => {
    if (e.target.closest('[data-close]')) close();
    else if (e.target === modal) close();   // padding area around the sheet
  });
  prevBtn.addEventListener('click', () => go(-1));
  nextBtn.addEventListener('click', () => go(1));

  /* keyboard: ← → to switch, Esc to close, focus trap */
  addEventListener('keydown', e => {
    if (modal.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowRight' && !e.target.closest('input,textarea')) { e.preventDefault(); go(1); }
    else if (e.key === 'ArrowLeft' && !e.target.closest('input,textarea')) { e.preventDefault(); go(-1); }
    else if (e.key === 'Tab') {
      const f = [...modal.querySelectorAll('button:not([disabled]), a[href], iframe, [tabindex]:not([tabindex="-1"])')].filter(el => el.offsetParent !== null);
      if (!f.length) return;
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && (document.activeElement === first || document.activeElement === sheet)) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* touch: follow the finger. horizontal = switch, downward at top = close.
     Vertical scrolling inside the card stays native and never closes it. */
  let sx = 0, sy = 0, dx = 0, dy = 0, axis = null, tracking = false, startTop = 0;
  sheet.addEventListener('touchstart', e => {
    if (e.touches.length !== 1 || busy) { tracking = false; return; }
    const t = e.touches[0];
    sx = t.clientX; sy = t.clientY; dx = dy = 0; axis = null;
    startTop = scroller.scrollTop;
    tracking = !e.target.closest('iframe, input, textarea, select, .no-swipe');
  }, { passive: true });

  sheet.addEventListener('touchmove', e => {
    if (!tracking) return;
    const t = e.touches[0];
    dx = t.clientX - sx; dy = t.clientY - sy;
    if (!axis) {
      if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
      if (Math.abs(dx) > Math.abs(dy) * 1.15) axis = 'x';
      else if (dy > 0 && startTop <= 0 && scroller.scrollTop <= 0) axis = 'y';
      else { axis = 'scroll'; tracking = false; return; }
    }
    e.preventDefault();
    sheet.style.transition = 'none';
    if (axis === 'x') {
      const x = group.length < 2 ? dx * .3 : dx;
      sheet.style.transform = `translateX(${x}px) rotate(${x / 80}deg)`;
      sheet.style.opacity = String(1 - Math.min(Math.abs(x) / 900, .35));
    } else {
      const y = Math.max(0, dy);
      sheet.style.transform = `translateY(${y}px) scale(${1 - Math.min(y, 500) / 5000})`;
      backdrop.style.transition = 'none';
      backdrop.style.opacity = String(1 - Math.min(y / 520, .7));
    }
  }, { passive: false });

  const end = () => {
    if (!axis || axis === 'scroll') { axis = null; return; }
    if (axis === 'x') {
      if (dx < -60) go(1, dx);
      else if (dx > 60) go(-1, dx);
      else snap();
    } else if (axis === 'y') {
      if (dy > 100) close(); else snap();
    }
    axis = null; tracking = false;
  };
  sheet.addEventListener('touchend', end);

  /* PC: drag with the mouse left/right to switch cards */
  let md = null, dragged = false;
  sheet.addEventListener('pointerdown', e => {
    if (e.pointerType !== 'mouse' || e.button !== 0 || busy) return;
    if (e.target.closest('a, button, iframe, input, textarea, select, .no-swipe')) return;
    md = { x: e.clientX, y: e.clientY, axis: null, dx: 0 };
    dragged = false;
  });
  addEventListener('pointermove', e => {
    if (!md || e.pointerType !== 'mouse') return;
    const dx = e.clientX - md.x, dy = e.clientY - md.y;
    if (!md.axis) {
      if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
      md.axis = Math.abs(dx) > Math.abs(dy) ? 'x' : 'none';
      if (md.axis === 'x') { sheet.classList.add('dragging'); getSelection()?.removeAllRanges(); }
    }
    if (md.axis !== 'x') return;
    e.preventDefault();
    md.dx = dx; dragged = true;
    sheet.style.transition = 'none';
    sheet.style.transform = `translateX(${dx}px) rotate(${dx / 80}deg)`;
    sheet.style.opacity = String(1 - Math.min(Math.abs(dx) / 900, .35));
  });
  addEventListener('pointerup', e => {
    if (!md || e.pointerType !== 'mouse') return;
    const { axis, dx } = md;
    md = null;
    sheet.classList.remove('dragging');
    if (axis !== 'x') return;
    if (dx < -60) go(1, dx); else if (dx > 60) go(-1, dx); else snap();
  });
  /* a drag that ends outside the card must not count as a click on the backdrop */
  modal.addEventListener('click', e => { if (dragged) { e.stopPropagation(); dragged = false; } }, true);

  /* PC: two-finger horizontal swipe on a trackpad */
  let wheelX = 0, wheelLock = 0;
  sheet.addEventListener('wheel', e => {
    if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;   // vertical = normal scroll
    e.preventDefault();
    const now = Date.now();
    if (now < wheelLock) return;
    wheelX += e.deltaX;
    if (Math.abs(wheelX) > 70) {
      go(wheelX > 0 ? 1 : -1);
      wheelX = 0;
      wheelLock = now + 700;
    }
    clearTimeout(sheet._wt);
    sheet._wt = setTimeout(() => { wheelX = 0; }, 180);
  }, { passive: false });
  sheet.addEventListener('touchcancel', () => { axis = null; tracking = false; snap(); });
})();
