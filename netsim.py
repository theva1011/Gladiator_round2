"""Animated view of one trusted-node network run (Secure network tab).
Built from the real relay_network() result, so every input change gives a new animation."""
import json

import numpy as np


def _photons(r, k=10):
    """The first k photons of a link; swap in one error photon if the run has errors but none are in view."""
    idx = list(range(min(k, r["n"])))
    errs = np.flatnonzero(r["match"] & r["err"])
    if errs.size and not any(r["match"][i] and r["err"][i] for i in idx):
        idx[-1] = int(errs[0])
    check, keep = set(r["check"].tolist()), set(r["keep"].tolist())
    return [dict(a=int(r["a_bits"][i]), ab=int(r["a_bases"][i]), s=float(r["sent"][i]) % 180,
                 t=bool(r["tapped"][i]), eb=int(r["e_bases"][i]), e=float(r["after_eve"][i]) % 180,
                 f=bool(r["flipped"][i]), r=float(r["arrived"][i]) % 180, bb=int(r["b_bases"][i]),
                 b=int(r["b_bits"][i]), m=bool(r["match"][i]), x=bool(r["err"][i]),
                 u="check" if i in check else "key" if i in keep else "drop") for i in idx]


def network_html(net, statuses, message, eve_link, correct, ignore):
    links = []
    for i, (l, status) in enumerate(zip(net["links"], statuses)):
        r, post, diag = l["run"], l["post"], l["diag"]
        links.append(dict(
            frm=l["frm"], to=l["to"], eve=eve_link == i, n=int(r["n"]), sifted=int(r["sifted"]),
            checked=int(r["check"].size), raw=int(r["key_alice"].size), qber=float(r["qber"]),
            baseline=float(diag["baseline"]), spy=bool(diag["suspect"]), failed=bool(l["failed"]),
            status=status, ph=_photons(r),
            post=None if post is None else dict(fixed=int(post["fixed"]), leaked=int(post["leaked"]),
                                                final=int(post["final"]), ok=bool(post["ok"]))))
    if not net["ok"]:
        result = "ignored" if ignore else "blocked"
    else:
        result = "ok" if net["received"] == message else "garbled"
    data = dict(nodes=net["nodes"], links=links, message=message, received=net["received"],
                cipher=np.packbits(net["cipher"].astype(np.uint8)).tobytes().hex(),
                keyErrors=int(net["key_errors"]), bits=int(net["msg_bits"].size),
                correct=bool(correct), result=result)
    blob = json.dumps(data).replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", blob)


TEMPLATE = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{--navy:#0B3D91;--sky:#3BA7F2;--aqua:#7FE7D6;--mist:#E8F6FF;--ink:#0A2540;--muted:#4A6283;--line:#C5E2F5;--red:#C2362F}
*{box-sizing:border-box}
body{margin:0;font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:var(--ink);background:transparent}
#app{background:#fff;border:1px solid var(--line);border-radius:18px;padding:14px 16px 10px;box-shadow:0 4px 18px -10px rgba(11,61,145,.35)}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.steps{display:flex;gap:4px;flex-wrap:wrap}
.chip{font-size:12px;font-weight:600;padding:5px 10px;border-radius:999px;background:var(--mist);color:var(--muted);transition:background .3s,color .3s}
.chip.on{background:var(--navy);color:#fff}.chip.done{background:#DCEFFD;color:var(--navy)}
.ctrl{display:flex;gap:6px}
button{font:600 12px 'Plus Jakarta Sans',sans-serif;border:1px solid var(--line);background:#fff;color:var(--navy);border-radius:10px;padding:6px 12px;cursor:pointer}
button:hover{background:var(--mist)}button:focus-visible{outline:2px solid var(--sky);outline-offset:2px}
button.primary{background:var(--navy);color:#fff;border-color:var(--navy)}
.cap{margin:10px 2px 2px;min-height:44px;font-size:14px;line-height:1.45}
.cap b{color:var(--navy)}
svg{width:100%;height:auto;display:block}
svg text{font-family:'Plus Jakarta Sans',sans-serif}
.mono{font-family:'JetBrains Mono',monospace}
.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:11.5px;color:var(--muted);border-top:1px solid var(--mist);padding-top:8px;margin-top:4px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.dot{width:12px;height:12px;border-radius:50%;border:2px solid var(--sky);display:inline-block}
</style></head><body>
<div id="app">
  <div class="top"><div class="steps" id="steps"></div>
    <div class="ctrl"><button id="play" class="primary">Pause</button><button id="speed">Speed 1×</button>
      <button id="replay">Replay</button><button id="skip">Skip to end</button></div></div>
  <div class="cap" id="cap" aria-live="polite"></div>
  <svg id="sv" viewBox="0 0 1000 470" role="img" aria-label="Animated QKD network simulation"></svg>
  <div class="legend">
    <span><i class="dot"></i>photon: the line is its polarisation (| — / \)</span>
    <span><i class="dot" style="border-color:#C2362F"></i>changed by Eve</span>
    <span><i class="dot" style="border-color:#C26A12"></i>flipped by noise</span>
    <span>cards: top = sent, bottom = read; faded = filters differ</span>
  </div>
</div>
<script>
const D = __DATA__;
const NS = 'http://www.w3.org/2000/svg', sv = document.getElementById('sv');
const C = {navy:'#0B3D91', sky:'#3BA7F2', aqua:'#7FE7D6', mist:'#E8F6FF', ink:'#0A2540', muted:'#4A6283',
           line:'#C5E2F5', red:'#C2362F', redbg:'#FDE8E7', amber:'#C26A12', ok:'#0F7B6C', okbg:'#DDF7F2'};
const W = 1000, FY = 190, PUB = 72, N = D.nodes.length, span = (W - 180) / (N - 1);
const nx = D.nodes.map((_, i) => 90 + i * span), nodeW = Math.min(130, span * 0.5);
const K = Math.max(3, Math.min(10, Math.floor((span - 20) / 38))), cw = (span - 20) / K;
const STEPS = ['Send photons', 'Compare filters', 'QBER check', D.correct ? 'Fix & shrink key' : 'Raw key',
               'Forward key', 'Encrypt & deliver'];
const BAS = b => b ? '×' : '+';
const pct = v => (100 * v).toFixed(1) + ' %';
const short = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
const STOP = {};
let SPEED = matchMedia('(prefers-reduced-motion: reduce)').matches ? 40 : 1, BASE = 1, RUN = 0, paused = false;

function el(tag, a = {}, parent = sv) {
  const e = document.createElementNS(NS, tag);
  for (const k in a) e.setAttribute(k, a[k]);
  parent.appendChild(e); return e;
}
function txt(x, y, s, a = {}, parent = sv) { const t = el('text', {x, y, ...a}, parent); t.textContent = s; return t; }
function steps(on) {
  document.getElementById('steps').innerHTML = STEPS.map((s, i) =>
    `<span class="chip ${i < on ? 'done' : i === on ? 'on' : ''}">${i + 1} ${s}</span>`).join('');
}
function caption(html) { document.getElementById('cap').innerHTML = html; }
const esc = s => s.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));

async function run() {
  const me = ++RUN;
  document.getAnimations().forEach(a => a.cancel());
  sv.innerHTML = ''; paused = false; document.getElementById('play').textContent = 'Pause';
  const anim = (e, kf, ms, o = {}) => {
    const a = e.animate(kf, {duration: ms, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards', ...o});
    a.playbackRate = SPEED; return a.finished;
  };
  const hold = el('g');
  const wait = ms => anim(hold, [{opacity: 1}, {opacity: 1}], ms);
  const W8 = async p => { try { await p; } catch (e) {} if (me !== RUN) throw STOP; };
  const fadeIn = (e, ms = 400) => anim(e, [{opacity: 0}, {opacity: 1}], ms);
  const box0 = (e, o = 'center') => { e.style.transformBox = 'fill-box'; e.style.transformOrigin = o; return e; };
  const grow = (e, from, ms) => anim(box0(e, 'left center'), [{transform: `scaleX(${from})`}, {transform: 'scaleX(1)'}], ms);
  const pop = (e, ms = 450) => anim(box0(e), [{opacity: 0, transform: 'scale(.6)'}, {opacity: 1, transform: 'scale(1)'}],
                                    ms, {easing: 'cubic-bezier(.34,1.56,.64,1)'});
  try {
    // ---------- scene: public channel, fibres, stations
    const pub = el('g', {opacity: 0});
    el('line', {x1: nx[0], y1: PUB, x2: nx[N - 1], y2: PUB, stroke: C.line, 'stroke-width': 2, 'stroke-dasharray': '6 6'}, pub);
    txt((nx[0] + nx[N - 1]) / 2, PUB - 10, 'public channel (internet): anyone can listen', {'text-anchor': 'middle', 'font-size': 12, fill: C.muted}, pub);
    const fib = [], linkG = [];
    for (let i = 0; i < N - 1; i++) {
      const g = el('g', {opacity: 0}); linkG.push(g);
      fib.push(el('line', {x1: nx[i], y1: FY, x2: nx[i + 1], y2: FY, stroke: C.sky, 'stroke-width': 3, 'stroke-linecap': 'round'}, g));
      txt((nx[i] + nx[i + 1]) / 2, FY + 24, 'quantum fibre', {'text-anchor': 'middle', 'font-size': 11, fill: C.muted}, g);
    }
    const nodeG = D.nodes.map((name, i) => {
      const g = el('g', {opacity: 0});
      el('rect', {x: nx[i] - nodeW / 2, y: FY - 22, width: nodeW, height: 44, rx: 12, fill: i === 0 || i === N - 1 ? C.navy : '#fff',
                  stroke: C.navy, 'stroke-width': 2}, g);
      txt(nx[i], FY + 5, short(name, Math.max(6, Math.floor(nodeW / 8.5))), {'text-anchor': 'middle', 'font-size': 14,
          'font-weight': 700, fill: i === 0 || i === N - 1 ? '#fff' : C.navy}, g);
      txt(nx[i], FY - 30, i === 0 ? 'sender' : i === N - 1 ? 'receiver' : 'trusted relay',
          {'text-anchor': 'middle', 'font-size': 11, fill: C.muted}, g);
      return g;
    });
    steps(0);
    caption(`<b>${esc(D.nodes[0])}</b> wants to send a secret message to <b>${esc(D.nodes[N - 1])}</b>` +
            (N > 2 ? ` through ${N - 2} trusted relay${N > 3 ? 's' : ''}` : '') +
            `. Every neighbouring pair is joined by a <b>quantum fibre</b> (for photons) and everyone shares the <b>public internet</b>.`);
    await W8(fadeIn(pub)); for (const g of nodeG) await W8(fadeIn(g, 260)); for (const g of linkG) await W8(fadeIn(g, 260));
    await W8(wait(900));

    // ---------- 1. photons
    const eveL = D.links.findIndex(l => l.eve);
    caption(`<b>Step 1.</b> Each link runs BB84 on its own: the left station sends single photons with a random bit and a random filter. ` +
            `Showing ${K} of ${D.links[0].n} photons per link.` +
            (eveL >= 0 ? ` <b style="color:${C.red}">Eve</b> taps ${esc(D.links[eveL].frm)} → ${esc(D.links[eveL].to)}: ` +
             `she measures with her own random filter and sends a new photon. A wrong guess changes it (red).` : ''));
    let eveG = null, eveF = null;
    if (eveL >= 0) {
      const ex = (nx[eveL] + nx[eveL + 1]) / 2;
      eveG = el('g', {opacity: 0});
      el('line', {x1: ex, y1: 140, x2: ex, y2: FY - 4, stroke: C.red, 'stroke-width': 2, 'stroke-dasharray': '3 3'}, eveG);
      el('rect', {x: ex - 34, y: 112, width: 68, height: 28, rx: 14, fill: C.redbg, stroke: C.red, 'stroke-width': 1.5}, eveG);
      txt(ex - 10, 131, 'Eve', {'text-anchor': 'middle', 'font-size': 13, 'font-weight': 800, fill: C.red}, eveG);
      eveF = txt(ex + 18, 132, '', {'text-anchor': 'middle', 'font-size': 16, 'font-weight': 800, fill: C.red}, eveG);
      await W8(pop(eveG));
    }
    const filt = D.links.map((l, i) => ({
      a: txt(nx[i] + nodeW / 2 + 18, FY - 12, '', {'text-anchor': 'middle', 'font-size': 15, 'font-weight': 800, fill: C.navy}),
      b: txt(nx[i + 1] - nodeW / 2 - 18, FY - 12, '', {'text-anchor': 'middle', 'font-size': 15, 'font-weight': 800, fill: C.navy})}));
    const rowY = 262;
    txt(nx[0] - 4, rowY + 4, 'sent', {'text-anchor': 'end', 'font-size': 11, fill: C.muted});
    txt(nx[0] - 4, rowY + 26, 'read', {'text-anchor': 'end', 'font-size': 11, fill: C.muted});
    const cards = D.links.map(() => []);

    async function photon(li, k, p) {
      const x0 = nx[li] + nodeW / 2 + 6, x1 = nx[li + 1] - nodeW / 2 - 6, xm = (x0 + x1) / 2, xq = x0 + 0.78 * (x1 - x0);
      const g = el('g'), ring = el('circle', {r: 10, fill: '#fff', stroke: C.sky, 'stroke-width': 2.5}, g);
      const bar = el('line', {x1: 0, y1: -7, x2: 0, y2: 7, stroke: C.navy, 'stroke-width': 2.5, 'stroke-linecap': 'round', transform: `rotate(${p.s})`}, g);
      const at = x => `translate(${x}px, ${FY}px)`;
      filt[li].a.textContent = BAS(p.ab);
      const moveTo = (a, b, ms) => anim(g, [{transform: at(a)}, {transform: at(b)}], ms, {easing: 'linear'});
      g.style.transform = at(x0);
      await W8(moveTo(x0, xm, 800));
      if (D.links[li].eve && p.t) {
        eveF.textContent = BAS(p.eb);
        anim(box0(eveG), [{transform: 'scale(1)'}, {transform: 'scale(1.08)'}, {transform: 'scale(1)'}], 300);
        await W8(wait(220));
        if (p.e !== p.s) { bar.setAttribute('transform', `rotate(${p.e})`); ring.setAttribute('stroke', C.red); bar.setAttribute('stroke', C.red); }
      }
      await W8(moveTo(xm, xq, 450));
      if (p.f) {
        bar.setAttribute('transform', `rotate(${p.r})`); ring.setAttribute('stroke', C.amber);
        anim(box0(ring), [{transform: 'scale(1)'}, {transform: 'scale(1.5)'}, {transform: 'scale(1)'}], 300);
      }
      await W8(moveTo(xq, x1, 350));
      filt[li].b.textContent = BAS(p.bb);
      anim(g, [{opacity: 1}, {opacity: 0}], 250);
      const cx = nx[li] + 10 + (k + 0.5) * cw, c = el('g', {opacity: 0});
      const rect = el('rect', {x: cx - cw / 2 + 2, y: rowY - 14, width: cw - 4, height: 48, rx: 8, fill: C.mist, stroke: C.line}, c);
      txt(cx, rowY + 4, BAS(p.ab) + ' ' + p.a, {'text-anchor': 'middle', 'font-size': 13, 'font-weight': 700, fill: C.navy, class: 'mono'}, c);
      const bt = txt(cx, rowY + 26, BAS(p.bb) + ' ' + p.b, {'text-anchor': 'middle', 'font-size': 13, 'font-weight': 700, fill: C.ink, class: 'mono'}, c);
      cards[li][k] = {c, rect, bt, p, cx};
      await W8(fadeIn(c, 250));
    }
    const jobs = [];
    for (let k = 0; k < K; k++) {
      D.links.forEach((l, li) => { if (l.ph[k]) jobs.push(photon(li, k, l.ph[k])); });
      await W8(wait(330));
    }
    await W8(Promise.all(jobs));
    await W8(wait(700));

    // ---------- 2. compare filters (sifting)
    steps(1);
    caption(`<b>Step 2.</b> Both ends say <b>only their filters</b> out loud on the public channel, never the bits. ` +
            `Where the filters differ, the bit is a coin toss, so that photon is thrown away (faded). About half survive: ` +
            D.links.map(l => `${l.sifted} of ${l.n}`).join(', ') + '.');
    for (const row of cards) for (const q of row) if (q) {
      if (!q.p.m) anim(q.c, [{opacity: 1}, {opacity: 0.18}], 600);
      else q.rect.setAttribute('stroke', C.sky);
    }
    await W8(wait(1800));
    caption(`They then reveal a random <b>sample</b> of the kept bits (“check”) to count errors; the rest become the <b>key</b>. ` +
            `A red card is a bit Bob read wrong even though the filters matched.`);
    for (const row of cards) for (const q of row) if (q && q.p.m) {
      const tag = txt(q.cx, rowY + 50, q.p.u === 'check' ? 'check' : 'key', {'text-anchor': 'middle', 'font-size': 10.5,
                      'font-weight': 700, fill: q.p.u === 'check' ? C.sky : C.ok}, q.c);
      fadeIn(tag, 300);
      if (q.p.x) {
        q.rect.setAttribute('fill', C.redbg); q.rect.setAttribute('stroke', C.red); q.bt.setAttribute('fill', C.red);
        if (q.p.u === 'key') q.rect.setAttribute('stroke-dasharray', '4 3');
        anim(q.rect, [{opacity: .3}, {opacity: 1}, {opacity: .3}, {opacity: 1}], 900);
      }
    }
    await W8(wait(2200));

    // ---------- 3. QBER meter
    steps(2);
    caption(`<b>Step 3.</b> QBER = wrong ÷ checked, over <b>all</b> checked bits of the real run (` +
            D.links.map(l => l.checked).join(', ') + ` bits). Above <b>11 %</b> the key is unsafe. ` +
            `Each link is also compared with its usual noise level, so a spy is caught even below 11 %.`);
    const MAXQ = 0.35;
    const meters = D.links.map((l, i) => {
      const x0 = nx[i] + 18, w = span - 36, y = 352, g = el('g', {opacity: 0});
      txt(x0, y - 8, 'QBER', {'font-size': 11, 'font-weight': 700, fill: C.muted}, g);
      const val = txt(x0 + w, y - 8, '', {'text-anchor': 'end', 'font-size': 13, 'font-weight': 800, fill: C.navy}, g);
      el('rect', {x: x0, y, width: w, height: 12, rx: 6, fill: C.mist}, g);
      const fill = el('rect', {x: x0, y, width: 0, height: 12, rx: 6, fill: C.sky}, g);
      const lx = x0 + w * 0.11 / MAXQ;
      el('line', {x1: lx, y1: y - 4, x2: lx, y2: y + 16, stroke: C.ink, 'stroke-width': 1.5, 'stroke-dasharray': '3 2'}, g);
      txt(lx, y + 28, '11 % limit', {'text-anchor': 'middle', 'font-size': 10, fill: C.ink}, g);
      if (l.baseline > 0.002) {
        const bx = x0 + w * Math.min(l.baseline, MAXQ) / MAXQ;
        el('line', {x1: bx, y1: y - 4, x2: bx, y2: y + 16, stroke: C.muted, 'stroke-width': 1.5}, g);
        txt(bx, y - 8, 'usual', {'text-anchor': 'middle', 'font-size': 10, fill: C.muted}, g);
      }
      return {g, fill, val, x0, w, y, l};
    });
    for (const m of meters) await W8(fadeIn(m.g, 250));
    await W8(Promise.all(meters.map(async m => {
      const q = isNaN(m.l.qber) ? 0 : m.l.qber;
      if (m.l.failed) m.fill.setAttribute('fill', C.red);
      m.fill.setAttribute('width', Math.max(2, m.w * Math.min(q, MAXQ) / MAXQ));
      await grow(m.fill, 0, 1400);
      m.val.textContent = pct(q);
    })));
    meters.forEach((m, i) => {
      const bad = m.l.failed, g = el('g', {opacity: 0});
      const label = short(m.l.status, Math.floor(m.w / 6.4));
      const tw = Math.min(m.w, 14 + label.length * 6.6);
      el('rect', {x: m.x0 + m.w / 2 - tw / 2, y: m.y + 36, width: tw, height: 24, rx: 12, fill: bad ? C.redbg : C.okbg}, g);
      txt(m.x0 + m.w / 2, m.y + 52, label, {'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 700, fill: bad ? C.red : C.ok}, g);
      pop(g);
      fib[i].setAttribute('stroke', bad ? C.red : C.navy);
      if (bad) { anim(fib[i], [{opacity: 1}, {opacity: .35}, {opacity: 1}], 500, {iterations: 3}); }
    });
    await W8(wait(2400));

    // ---------- 4. error correction + privacy amplification
    steps(3);
    caption(D.correct
      ? `<b>Step 4.</b> <b>Error correction</b> compares block parities in public to find and fix bits that noise flipped. ` +
        `<b>Privacy amplification</b> then shrinks the key with a random hash, so anything Eve learned is erased.`
      : `<b>Step 4.</b> Error correction is <b>off</b>: each link uses its raw key as it is, with any noise errors still inside.`);
    const maxRaw = Math.max(...D.links.map(l => l.raw), 1);
    await W8(Promise.all(D.links.map(async (l, i) => {
      const x0 = nx[i] + 18, w = span - 36, y = 432, g = el('g', {opacity: 0});
      const wRaw = w * l.raw / maxRaw;
      const bar = el('rect', {x: x0, y, width: wRaw, height: 12, rx: 6, fill: l.failed ? C.line : C.aqua}, g);
      const lab = txt(x0, y + 30, `raw key ${l.raw} bits`, {'font-size': 11.5, 'font-weight': 600, fill: C.ink}, g);
      await fadeIn(g, 300);
      if (l.failed) {
        el('line', {x1: x0, y1: y + 6, x2: x0 + wRaw, y2: y + 6, stroke: C.red, 'stroke-width': 2}, g);
        lab.textContent = 'key discarded'; lab.setAttribute('fill', C.red); return;
      }
      if (D.correct && l.post && l.post.ok) {
        await anim(hold, [{opacity: 1}, {opacity: 1}], 500);
        const wFin = Math.max(4, w * l.post.final / maxRaw);
        bar.setAttribute('width', wFin);
        await grow(bar, wRaw / wFin, 1300);
        lab.textContent = `${l.post.fixed} fixed · ${l.post.leaked} leaked · final ${l.post.final} bits`;
      }
    })));
    await W8(wait(1800));

    // ---------- 5. key forwarding
    steps(4);
    const blocked = D.result === 'blocked';
    if (N > 2 && !blocked) {
      caption(`<b>Step 5.</b> Each relay announces <b>left key XOR right key</b> on the public channel. ` +
              `On its own it reveals nothing, but <b>${esc(D.nodes[N - 1])}</b> XORs it into its own key and ends up with ` +
              `<b>${esc(D.nodes[0])}</b>'s key. That is why relays must be <b>trusted</b>: they see the keys.`);
      await W8(Promise.all(nx.slice(1, -1).map(async (x, j) => {
        const g = el('g'); el('rect', {x: -30, y: -12, width: 60, height: 24, rx: 12, fill: C.navy}, g);
        txt(0, 5, 'K ⊕ K', {'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700, fill: '#fff', class: 'mono'}, g);
        const at = (a, b) => `translate(${a}px, ${b}px)`;
        await anim(g, [{transform: at(x, FY - 34), opacity: 0}, {transform: at(x, PUB), opacity: 1}], 700);
        await anim(g, [{transform: at(x, PUB)}, {transform: at(nx[N - 1], PUB)}], 1100 + 200 * j, {easing: 'ease-in-out'});
        await anim(g, [{transform: at(nx[N - 1], PUB), opacity: 1}, {transform: at(nx[N - 1], FY - 30), opacity: 0}], 500);
      })));
    } else {
      caption(blocked ? `<b>Step 5.</b> A link failed, so there is no shared key to forward.`
                      : `<b>Step 5.</b> Direct link: ${esc(D.nodes[0])} and ${esc(D.nodes[N - 1])} already share the key.`);
      await W8(wait(1500));
    }

    // ---------- 6. encrypt and deliver
    steps(5);
    const box = (x, y, s, fill, color, mono = false) => {
      const g = el('g', {opacity: 0}), w = 170;
      const bx = Math.min(Math.max(x - w / 2, 4), W - w - 4);
      const r = el('rect', {x: bx, y, width: w, height: 30, rx: 10, fill, stroke: color, 'stroke-width': 1.5}, g);
      const t = txt(bx + w / 2, y + 20, s, {'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700, fill: color, class: mono ? 'mono' : ''}, g);
      return {g, t, r};
    };
    const src = box(nx[0], 108, '“' + short(D.message, 20) + '”', '#fff', C.navy);
    caption(`<b>Step 6.</b> One-time pad: message bits XOR key bits = <b>ciphertext</b>. Only the ciphertext travels on the public channel.`);
    await W8(fadeIn(src.g));
    await W8(wait(900));
    src.t.textContent = D.cipher.slice(0, 18) + '…'; src.t.setAttribute('class', 'mono');
    await W8(anim(src.g, [{opacity: .3}, {opacity: 1}], 500));
    if (blocked) {
      const bad = D.links.filter(l => l.failed).map(l => `${esc(l.frm)} → ${esc(l.to)}`).join(', ');
      await W8(wait(500));
      src.r.setAttribute('fill', C.red); src.r.setAttribute('stroke', C.red);
      src.t.setAttribute('fill', '#fff'); src.t.setAttribute('class', ''); src.t.textContent = 'NOT SENT: link blocked';
      await W8(pop(src.g));
      caption(`<b style="color:${C.red}">Message not sent.</b> The alarm on ${bad} stopped the transfer: no key was trusted, so nothing leaks to Eve.`);
    } else {
      const env = el('g'), at = (a, b) => `translate(${a}px, ${b}px)`;
      el('rect', {x: -40, y: -11, width: 80, height: 22, rx: 11, fill: C.sky}, env);
      txt(0, 4, 'ciphertext', {'text-anchor': 'middle', 'font-size': 11, 'font-weight': 700, fill: '#fff'}, env);
      await W8(anim(env, [{transform: at(nx[0], 108), opacity: 0}, {transform: at(nx[0], PUB), opacity: 1}], 600));
      await W8(anim(env, [{transform: at(nx[0], PUB)}, {transform: at(nx[N - 1], PUB)}], 1600, {easing: 'ease-in-out'}));
      await W8(anim(env, [{transform: at(nx[N - 1], PUB), opacity: 1}, {transform: at(nx[N - 1], 120), opacity: 0}], 500));
      const good = D.result === 'ok';
      const dst = box(nx[N - 1], 108, '“' + short(D.received, 20) + '”', good ? C.okbg : '#FFF1DF', good ? C.ok : C.amber);
      await W8(pop(dst.g));
      caption(good
        ? `<b style="color:${C.ok}">Delivered.</b> ${esc(D.nodes[N - 1])} XORs the ciphertext with the same key and reads “${esc(short(D.message, 60))}”. Key bits that differ: 0 of ${D.bits}.`
        : D.result === 'ignored'
          ? `<b style="color:${C.amber}">Alarm ignored.</b> The key was damaged (${D.keyErrors} of ${D.bits} bits differ), so the message arrives garbled, and Eve may know part of it.`
          : `<b style="color:${C.amber}">Garbled.</b> All links passed, but without error correction ${D.keyErrors} of ${D.bits} key bits differ, so parts of the message are wrong.`);
    }
    steps(6);
  } catch (e) { if (e !== STOP) console.error(e); }
  if (me === RUN && SPEED > 8) setSpeed(BASE);
}

function setSpeed(s) {
  SPEED = s; document.getAnimations().forEach(a => { if (a.playState !== 'finished') a.updatePlaybackRate(s); });
  document.getElementById('speed').textContent = 'Speed ' + (s > 8 ? '1' : s) + '×';
}
document.getElementById('speed').onclick = () => { BASE = BASE === 1 ? 2 : BASE === 2 ? 0.5 : 1; setSpeed(BASE); };
document.getElementById('skip').onclick = () => setSpeed(60);
document.getElementById('replay').onclick = () => run();
document.getElementById('play').onclick = e => {
  paused = !paused; e.target.textContent = paused ? 'Play' : 'Pause';
  document.getAnimations().forEach(a => { if (paused && a.playState === 'running') a.pause();
                                           else if (!paused && a.playState === 'paused') a.play(); });
};
steps(-1);
caption('The simulation starts when this panel is on screen.');
let started = false;
new IntersectionObserver(es => { if (!started && es.some(x => x.isIntersecting)) { started = true; run(); } })
  .observe(document.getElementById('app'));
</script></body></html>"""
