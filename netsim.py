"""3-D scroll story of one trusted-node network run (Secure network tab).
Built from the real relay_network() result, so every input change gives a new story."""
import html
import json

import numpy as np

import story


def _photons(r, k=10):
    """The first k photons of a link; swap in one error photon if the run has errors but none are in view."""
    idx = list(range(min(k, r["n"])))
    errs = np.flatnonzero(r["match"] & r["err"])
    if errs.size and not any(r["match"][i] and r["err"][i] for i in idx):
        idx[-1] = int(errs[0])
    check, keep = set(r["check"].tolist()), set(r["keep"].tolist())
    return [dict(s=float(r["sent"][i]) % 180, t=bool(r["tapped"][i]), e=float(r["after_eve"][i]) % 180,
                 f=bool(r["flipped"][i]), r=float(r["arrived"][i]) % 180, m=bool(r["match"][i]),
                 x=bool(r["err"][i]), u="check" if i in check else "key" if i in keep else "drop") for i in idx]


def network_data(net, statuses, message, eve_link, correct, ignore):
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
    return dict(nodes=net["nodes"], links=links, message=message, received=net["received"],
                cipher=np.packbits(net["cipher"].astype(np.uint8)).tobytes().hex(),
                keyErrors=int(net["key_errors"]), bits=int(net["msg_bits"].size),
                correct=bool(correct), result=result)


def _rows(items):
    return '<ul class="qkn-rows">' + "".join(
        f'<li class="{cls}"><span>{html.escape(a)}</span><b>{b}</b></li>' for a, b, cls in items) + "</ul>"


def _cards(d):
    """One card per step, filled with this run's numbers."""
    e = html.escape
    nodes, links, R = d["nodes"], d["links"], d["result"]
    name = lambda l: f"{l['frm']} → {l['to']}"
    eve = next((name(l) for l in links if l["eve"]), None)
    cards = [
        ("Your network: " + e(" → ".join(nodes)),
         f"{len(links)} link{'s' * (len(links) > 1)}, and each one makes its own key with BB84. The message "
         f"<b>“{e(d['message'][:60])}”</b> is {d['bits']} bits long, so every link needs a key at least that long."
         + _rows([("Eve", e(eve) if eve else "nobody", "bad" if eve else "ok"),
                  ("Error correction", "on" if d["correct"] else "off", "ok" if d["correct"] else "warn")])),
        ("1. Send photons",
         "Every link sends single photons, each with a random bit and a random filter. We show 10 per link; the "
         "simulator sends all of them. <b style='color:#C2362F'>Red</b> = changed by Eve, "
         "<b style='color:#C26A12'>amber</b> = flipped by noise."
         + _rows([(name(l), f"{l['n']} photons", "") for l in links])),
        ("2. Compare filters",
         "Both ends say only which filter they used, never the bit. Where the filters differ the photon is thrown "
         "away (faded tiles). A random sample of the rest is revealed to <b>check</b> for errors (sky tiles); "
         "the remainder becomes <b>key</b> (aqua). A red tile is an error."
         + _rows([(name(l), f"kept {l['sifted']} of {l['n']}", "") for l in links])),
        ("3. QBER check",
         "Each tower is the error rate of the checked bits (QBER, Quantum Bit Error Rate). The white ring is the "
         "11 % limit; the grey ring is the link's usual noise. Clearly above usual means a spy."
         + _rows([(name(l), f"{l['qber']:.1%} · {e(l['status'])}", "bad" if l["failed"] else "ok") for l in links])),
        ("4. Fix & shrink the key" if d["correct"] else "4. Raw key (no error correction)",
         ("Error correction finds and fixes the bits noise flipped. Privacy amplification then shrinks the key "
          "so Eve's scraps of knowledge vanish, so the bar gets shorter." if d["correct"] else
          "Error correction is off, so any noise errors stay in the key.")
         + _rows([(name(l), "key discarded" if l["failed"] else
                   (f"{l['post']['fixed']} fixed · final {l['post']['final']} bits" if l["post"] else f"raw {l['raw']} bits"),
                   "bad" if l["failed"] else "ok") for l in links])),
        ("5. Forward the key",
         ("Each relay holds two keys. It announces <b>left key XOR right key</b> on the public channel. On its own "
          f"that reveals nothing, but {e(nodes[-1])} XORs it into its own key and gets {e(nodes[0])}'s key. "
          "So every relay must be <b>trusted</b>." if len(nodes) > 2 else
          f"A direct link: {e(nodes[0])} and {e(nodes[-1])} already share the same key, so nothing to forward.")),
    ]
    if R == "blocked":
        why = "; ".join(f"{e(name(l))}: {e(l['status'])}" for l in links if l["failed"])
        cards.append(("6. Message not sent",
                      f"The alarm stopped it: {why}. The message never left {e(nodes[0])}, so nothing leaked."
                      + _rows([("Result", "blocked", "bad")])))
    else:
        txt = e(d["received"][:80])
        head, cls, note = {
            "ok": ("6. Delivered", "ok", f"The message is locked with a one-time pad (message XOR key) and only the "
                   f"scrambled bits travel in public. {e(nodes[-1])} unlocks it with the same key."),
            "garbled": ("6. Delivered, but garbled", "warn", f"All links passed, but without error correction "
                        f"{d['keyErrors']} of {d['bits']} key bits differ, so parts of the message are wrong."),
            "ignored": ("6. Alarm ignored", "bad", f"The message was sent anyway with a damaged key: {d['keyErrors']} "
                        f"of {d['bits']} bits differ, and Eve may know part of it."),
        }[R]
        cards.append((head, note + _rows([(f"{nodes[-1]} reads", f"“{txt}”", cls),
                                         ("Key bits that differ", f"{d['keyErrors']} of {d['bits']}", cls)])))
    return cards


NET_CSS = story.SCROLLY_CSS.replace("#qks", "#qkn") + """<style>
#qkn .qks-step{height:86vh}
#qkn .qkn-p{font-size:15px;line-height:1.6}
#qkn .qkn-rows{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}
#qkn .qkn-rows li{display:flex;justify-content:space-between;gap:12px;align-items:baseline;font-size:13.5px;
  background:#E8F6FF;border-radius:10px;padding:7px 10px}
#qkn .qkn-rows li span{color:#4A6283;font-weight:600}
#qkn .qkn-rows li b{font-variant-numeric:tabular-nums;text-align:right}
#qkn .qkn-rows li.ok{background:#E2F7F1}#qkn .qkn-rows li.ok b{color:#0F7B6C}
#qkn .qkn-rows li.bad{background:#FDE8E7}#qkn .qkn-rows li.bad b{color:#C2362F}
#qkn .qkn-rows li.warn{background:#FDF0E1}#qkn .qkn-rows li.warn b{color:#A85A0C}
#qkn .qks-lbl.tag{font-size:11.5px;padding:3px 9px;border-radius:999px;background:rgba(15,123,108,.9)}
#qkn .qks-lbl.tag.bad{background:rgba(194,54,47,.92)}
#qkn .qks-lbl.res{font-size:13px;padding:6px 11px;border-radius:12px;background:rgba(15,123,108,.92);max-width:280px;white-space:normal}
#qkn .qks-lbl.res.bad{background:rgba(194,54,47,.95)}#qkn .qks-lbl.res.warn{background:rgba(168,90,12,.95)}
#qkn .qks-lbl.mono{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:11.5px;color:#7FE7D6}
#qkn .qkn-hint{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);color:#9FC9F2;font-size:12px;z-index:1;pointer-events:none}
#qkn .qks-stage{touch-action:pan-y;cursor:grab}
</style>"""

# Main-page script (st.html with JavaScript). No HTML tag strings inside: Streamlit drops such scripts.
NET_JS = r"""<script>
(() => {
if (window.__qkNet) window.__qkNet.dispose();          // a rerun replaces the story: free the old WebGL context
const wrap = document.getElementById('qkn');
if (!wrap || wrap.dataset.init) return; wrap.dataset.init = '1';
const D = __DATA__;
const stage = wrap.querySelector('.qks-stage'), steps = [...wrap.querySelectorAll('.qks-step')], S = steps.length;
const rail = wrap.querySelector('.qks-rail');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, x) => a + (b - a) * x;
const scroller = () => document.querySelector('[data-testid="stMain"]') || document.scrollingElement;
let pos = .5, target = .5, mx = 0, my = 0, px = 0, py = 0, yaw = 0, drag = null, three = null, shown = -1, raf = 0, alive = true;
window.__qkNet = { dispose() { alive = false; cancelAnimationFrame(raf); if (three) three.dispose(); } };

steps.forEach((s, k) => { const b = document.createElement('button'); b.setAttribute('aria-label', 'Step ' + k);
  b.onclick = () => jump(k); rail.appendChild(b); });
function jump(k) { const H = steps[0].offsetHeight || 1;
  scroller().scrollBy({ top: (k + .5 - target) * H, behavior: reduce ? 'auto' : 'smooth' }); }

wrap.addEventListener('pointermove', e => { const r = stage.getBoundingClientRect();
  mx = clamp((e.clientX - r.left) / r.width * 2 - 1, -1, 1); my = clamp((e.clientY - r.top) / r.height * 2 - 1, -1, 1);
  if (drag) { yaw = clamp(drag.yaw + (e.clientX - drag.x) * .006, -1.1, 1.1); } });
wrap.addEventListener('pointerleave', () => { mx = 0; my = 0; });
stage.addEventListener('pointerdown', e => { drag = { x: e.clientX, yaw }; stage.style.cursor = 'grabbing'; });
addEventListener('pointerup', () => { drag = null; stage.style.cursor = ''; });

function measure() { const H = steps[0].offsetHeight || 1;
  return clamp((stage.getBoundingClientRect().top - steps[0].getBoundingClientRect().top) / H + .5, .5, S - .001); }
function frame(now) {
  if (!alive) return; raf = requestAnimationFrame(frame);
  const r = stage.getBoundingClientRect();
  if (!r.width || r.bottom < 0 || r.top > innerHeight) return;
  target = measure(); pos = reduce ? target : pos + (target - pos) * .1;
  if (!reduce) { px += (mx - px) * .05; py += (my - py) * .05; }
  if (!drag) yaw *= .97;
  const k = Math.min(S - 1, Math.floor(target));
  if (k !== shown) { shown = k; steps.forEach((s, i) => s.classList.toggle('on', i === k));
    [...rail.children].forEach((b, i) => b.classList.toggle('on', i === k)); }
  if (three) three.draw(pos, now / 1000);
}
raf = requestAnimationFrame(frame);
import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js').then(T => { if (alive) three = build(T); })
  .catch(e => { console.error('3-D network view:', e); wrap.querySelector('.qks-fallback').style.display = 'block'; });

function build(T) {
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(2, devicePixelRatio)); stage.prepend(r.domElement);
  const scene = new T.Scene(); scene.fog = new T.Fog(0x061c44, 18, 40);
  const cam = new T.PerspectiveCamera(40, 2, .1, 120);
  scene.add(new T.AmbientLight(0xffffff, .55));
  const dl = new T.DirectionalLight(0xffffff, 1.15); dl.position.set(4, 8, 9); scene.add(dl);
  const C = { navy: 0x0B3D91, sky: 0x3BA7F2, aqua: 0x7FE7D6, red: 0xE5534B, amber: 0xF0A040, white: 0xffffff,
              green: 0x2BD19A, relay: 0x1C64C8, bob: 0x12489F, dim: 0x5B7FBF, violet: 0x8E8CF5 };
  const show = (o, s) => { o.visible = s > .01; o.scale.setScalar(Math.max(.001, s)); };
  const basic = (c, o) => new T.MeshBasicMaterial(o == null ? { color: c } : { color: c, transparent: true, opacity: o, depthWrite: false });
  const std = (c, em) => new T.MeshStandardMaterial({ color: c, roughness: .4, metalness: .15, emissive: em || 0 });

  const N = D.nodes.length, L = N - 1, span = Math.min(13, 4.4 * L);
  const X = D.nodes.map((_, i) => -span / 2 + span * i / L), bw = Math.min(1.8, span / L * .42);
  const mid = j => (X[j] + X[j + 1]) / 2, len = j => X[j + 1] - X[j] - bw;

  const grid = new T.GridHelper(60, 60, 0x3BA7F2, 0x2a5aa8); grid.material.transparent = true; grid.material.opacity = .15;
  grid.position.y = -.8; scene.add(grid);
  const NP = 600, pts = new Float32Array(NP * 3);
  for (let i = 0; i < NP; i++) { pts[i * 3] = (Math.random() - .5) * 44; pts[i * 3 + 1] = Math.random() * 13 - 2; pts[i * 3 + 2] = -Math.random() * 22 + 5; }
  const fg = new T.BufferGeometry(); fg.setAttribute('position', new T.BufferAttribute(pts, 3));
  const field = new T.Points(fg, new T.PointsMaterial({ color: C.aqua, size: .07, transparent: true, opacity: .65, depthWrite: false }));
  scene.add(field);

  // stations
  const nodeMats = D.nodes.map((_, i) => std(i === 0 ? C.navy : i === L ? C.bob : C.relay));
  D.nodes.forEach((_, i) => { const m = new T.Mesh(new T.BoxGeometry(bw, .95, .95), nodeMats[i]); m.position.x = X[i];
    m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), new T.LineBasicMaterial({ color: C.aqua, transparent: true, opacity: .8 })));
    scene.add(m); });
  // fibres
  const fib = D.links.map((l, j) => { const m = new T.Mesh(new T.CylinderGeometry(.04, .04, len(j), 12), basic(C.sky, .7));
    m.rotation.z = Math.PI / 2; m.position.x = mid(j); scene.add(m); return m; });
  // public channel high above, with flowing dots
  const PY = 2.9;
  const pub = new T.Mesh(new T.CylinderGeometry(.03, .03, span + bw, 12), basic(C.violet, .55)); pub.rotation.z = Math.PI / 2; pub.position.y = PY; scene.add(pub);
  const flow = [...Array(6)].map(() => { const m = new T.Mesh(new T.SphereGeometry(.05, 10, 8), basic(C.violet)); scene.add(m); return m; });
  // Eve
  const ej = D.links.findIndex(l => l.eve);
  const eve = new T.Group(), eveBody = new T.Mesh(new T.OctahedronGeometry(.4), std(C.red, 0x5a0d09)),
        eveRing = new T.Mesh(new T.TorusGeometry(.6, .025, 8, 48), basic(C.red, .6));
  const eveTap = new T.Mesh(new T.CylinderGeometry(.018, .018, 1.25, 8), basic(C.red, .5)); eveTap.position.y = -.75;
  eve.add(eveBody, eveRing, eveTap);
  eve.position.set(ej >= 0 ? mid(ej) : 0, 1.4, 0); eve.visible = ej >= 0; scene.add(eve);

  // photons, tiles, towers, key bars per link
  const sph = new T.SphereGeometry(.13, 20, 14), halo = new T.SphereGeometry(.26, 20, 14), barG = new T.BoxGeometry(.48, .05, .05);
  const tileG = new T.BoxGeometry(.17, .17, .05);
  const ang = d => Math.PI / 2 - d * Math.PI / 180;     // 0° = | (vertical), 90° = —
  const L3 = D.links.map((l, j) => {
    const ph = l.ph.map(() => { const g = new T.Group(), c = new T.Mesh(sph, basic(C.sky)), h = new T.Mesh(halo, basic(C.sky, .22)),
      b = new T.Mesh(barG, basic(C.white)); g.add(h, c, b); g.userData = { c, h, b }; scene.add(g); return g; });
    const gap = Math.min(.22, len(j) / (l.ph.length + 1));
    const tiles = l.ph.map((p, i) => { const col = p.m && p.x ? C.red : p.u === 'check' ? C.sky : p.u === 'key' ? C.aqua : C.dim;
      const m = new T.Mesh(tileG, basic(col, p.u === 'drop' ? .25 : .95)); m.position.set(mid(j) + (i - (l.ph.length - 1) / 2) * gap, .62, 0);
      scene.add(m); return m; });
    const hgt = clamp(l.qber / .25) * 2.2 + .04;
    const tower = new T.Mesh(new T.CylinderGeometry(.2, .2, 1, 24), std(l.failed ? C.red : C.green, l.failed ? 0x4a0a07 : 0x0b4a3a));
    tower.position.set(mid(j), 0, -.9); scene.add(tower);
    const lim = new T.Mesh(new T.TorusGeometry(.34, .025, 8, 40), basic(C.white, .9)); lim.rotation.x = Math.PI / 2;
    lim.position.set(mid(j), -.8 + .11 / .25 * 2.2, -.9); scene.add(lim);
    const base = new T.Mesh(new T.TorusGeometry(.3, .02, 8, 40), basic(0xB8C7DD, .8)); base.rotation.x = Math.PI / 2;
    base.position.set(mid(j), -.8 + clamp(l.baseline / .25) * 2.2, -.9); scene.add(base);
    const keyBar = new T.Mesh(new T.BoxGeometry(1, .2, .2), std(l.failed ? C.red : C.aqua, l.failed ? 0x4a0a07 : 0x1f5f55));
    keyBar.position.set(mid(j), 1.05, 0); scene.add(keyBar);
    return { l, j, ph, tiles, tower, hgt, lim, base, keyBar };
  });
  const maxRaw = Math.max(...D.links.map(l => l.raw), 1);
  const relays = D.nodes.slice(1, -1).map((_, i) => i + 1);
  const bub = relays.map(() => { const g = new T.Group(); g.add(new T.Mesh(new T.SphereGeometry(.22, 20, 14), basic(C.aqua)),
    new T.Mesh(new T.SphereGeometry(.4, 20, 14), basic(C.aqua, .2))); scene.add(g); return g; });
  const packet = new T.Mesh(new T.BoxGeometry(.42, .42, .42), std(C.violet, 0x2b2670)); scene.add(packet);
  const pktEdge = new T.LineSegments(new T.EdgesGeometry(packet.geometry), new T.LineBasicMaterial({ color: C.white })); packet.add(pktEdge);
  const fj = D.links.findIndex(l => l.failed);
  const wall = new T.Mesh(new T.TorusGeometry(.55, .07, 10, 40), basic(C.red)); wall.rotation.y = Math.PI / 2;
  wall.position.set(fj >= 0 ? X[fj] + bw / 2 + .35 : 0, 0, 0); scene.add(wall);
  const recvGlow = new T.Mesh(new T.SphereGeometry(1.1, 24, 16), basic(D.result === 'ok' ? C.green : D.result === 'blocked' ? C.red : C.amber, .18));
  recvGlow.position.x = X[L]; scene.add(recvGlow);

  // labels
  const labels = [];
  function label(txt, small, cls) { const d = document.createElement('div'); d.className = 'qks-lbl ' + (cls || ''); d.append(txt);
    if (small) { const s = document.createElement('small'); s.textContent = small; d.append(s); } stage.appendChild(d); labels.push(d); return d; }
  const v = new T.Vector3();
  function place(d, x, y, z, on) { d.style.opacity = on ? 1 : 0; if (!on) return; v.set(x, y, z).project(cam);
    d.style.left = ((v.x + 1) / 2 * stage.clientWidth) + 'px'; d.style.top = ((1 - v.y) / 2 * stage.clientHeight) + 'px'; }
  const nodeL = D.nodes.map((n, i) => label(n, i === 0 ? 'sender' : i === L ? 'receiver' : 'trusted relay'));
  const eveL = label('Eve', 'on this fibre', 'eve');
  const pubL = label('', 'public channel (internet): anyone can listen');
  const tagL = D.links.map(l => label((l.qber * 100).toFixed(1) + ' %', '', 'tag' + (l.failed ? ' bad' : '')));
  const keyL = D.links.map(l => label(l.failed ? 'key discarded' : l.post ? 'final ' + l.post.final + ' bits' : 'raw ' + l.raw + ' bits', '', 'tag' + (l.failed ? ' bad' : '')));
  const bubL = relays.map(() => label('K ⊕ K', '', 'mono'));
  const pktL = label((D.cipher || '').slice(0, 16) + '…', '', 'mono');
  const resL = label(D.result === 'blocked' ? 'NOT SENT: link blocked' : (D.result === 'ok' ? 'Delivered: ' : D.result === 'garbled' ? 'Garbled: ' : 'Alarm ignored: ') +
    '“' + D.received.slice(0, 48) + '”', '', 'res' + (D.result === 'ok' ? '' : D.result === 'garbled' ? ' warn' : ' bad'));

  const P = [
    [[0, 6.2, 12 + span * .45], [0, 1, 0]],
    [[-span * .3, 1.6, 7.4], [span * .12, .15, 0]],
    [[0, 3.4, 8.6 + span * .2], [0, .6, 0]],
    [[span * .12, 2.3, 8.8 + span * .25], [0, .6, -.6]],
    [[0, 3.6, 8.6 + span * .25], [0, 1, 0]],
    [[0, 2.6, 9.6 + span * .25], [0, 1.9, 0]],
    [[0, 4.2, 10.5 + span * .3], [0, 1.4, 0]],
  ];
  const look = new T.Vector3(), off = new T.Vector3();
  function resize() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
    r.setSize(w, h, false); cam.aspect = w / h;
    // desktop: the card covers the left ~42 %, so centre the scene in the free right part and fit it there
    const wide = w >= 760, fit = wide ? .5 / .29 : 1.15;
    cam.fov = Math.max(40, 2 * Math.atan((span / 2 + 1.8) * fit / (8.6 + span * .2) / cam.aspect) * 180 / Math.PI);
    if (wide) cam.setViewOffset(w, h, -w * .21, 0, w, h); else cam.setViewOffset(w, h, 0, h * .17, w, h);
    cam.updateProjectionMatrix(); }
  const ro = new ResizeObserver(resize); ro.observe(stage); resize();
  const travel = (i, u, s0, d) => clamp((u - s0 - i * .045) / d);

  function draw(p, clock) {
    const k = Math.min(S - 1, Math.floor(p)), u = p - k, w = smooth((u - .55) / .45), A = P[k], B = P[Math.min(S - 1, k + 1)];
    look.set(lerp(A[1][0], B[1][0], w), lerp(A[1][1], B[1][1], w), lerp(A[1][2], B[1][2], w));
    off.set(lerp(A[0][0], B[0][0], w) + px * .9, lerp(A[0][1], B[0][1], w) - py * .45, lerp(A[0][2], B[0][2], w)).sub(look);
    off.applyAxisAngle(new T.Vector3(0, 1, 0), yaw); cam.position.copy(look).add(off); cam.lookAt(look);
    if (!reduce) { field.rotation.y = clock * .01; eveRing.rotation.x = clock * 1.2; eveBody.rotation.y = clock; }
    flow.forEach((f, i) => { f.visible = !reduce; f.position.set(-span / 2 + (((clock * .12 + i / 6) % 1)) * span, PY, 0); });

    const checked = k >= 3;
    fib.forEach((f, j) => f.material.color.setHex(!checked ? C.sky : D.links[j].failed ? C.red : C.green));
    L3.forEach(o => { o.ph.forEach(q => show(q, 0)); o.tiles.forEach(t => show(t, 0)); o.tower.visible = o.lim.visible = o.base.visible = false; o.keyBar.visible = false; });
    bub.forEach(b => show(b, 0)); packet.visible = false; wall.visible = false; recvGlow.visible = false;
    const lab = { tag: false, key: false, bub: false, pkt: false, res: false };

    if (k === 1) L3.forEach(o => o.l.ph.forEach((p0, i) => { const x = travel(i, u, .05, .5), q = o.ph[i];
      show(q, x > 0 && x < 1 ? 1 : 0); q.position.set(X[o.j] + bw / 2 + len(o.j) * x, 0, 0);
      const changed = p0.t && Math.abs(p0.e - p0.s) > 1, deg = x < .5 ? p0.s : x < .75 ? p0.e : p0.r;
      q.userData.b.rotation.z = ang(deg);
      const col = changed && x > .5 ? C.red : p0.f && x > .75 ? C.amber : C.sky;
      q.userData.c.material.color.setHex(col); q.userData.h.material.color.setHex(col); }));
    if (k === 2) L3.forEach(o => o.tiles.forEach((t, i) => { const a = ease((u - .05 - i * .035) / .2); show(t, a);
      t.position.y = .62 + (1 - a) * .6; }));
    if (k === 3) { L3.forEach(o => { o.tower.visible = o.lim.visible = true; o.base.visible = o.l.baseline > .001;
      const g = ease((u - .05) / .4); o.tower.scale.set(1, o.hgt * g + .001, 1); o.tower.position.y = -.8 + o.hgt * g / 2; }); lab.tag = u > .3; }
    if (k === 4) { L3.forEach(o => { const b = o.keyBar, full = len(o.j) * .85 * o.l.raw / maxRaw; b.visible = true;
      const fin = o.l.post && o.l.post.ok ? len(o.j) * .85 * o.l.post.final / maxRaw : full, g = ease((u - .15) / .4);
      b.scale.set(Math.max(.05, o.l.failed ? full : lerp(full, fin, g)), 1, 1);
      b.position.y = o.l.failed ? 1.05 - g * 1.3 : 1.05; b.rotation.z = o.l.failed ? g * .5 : 0; }); lab.key = u > .2; }
    if (k === 5) relays.forEach((ri, i) => { const b = bub[i], up = ease((u - .05) / .3), go = ease((u - .38) / .35), dn = ease((u - .76) / .18);
      show(b, dn < 1 ? 1 : 0); b.position.set(lerp(X[ri], X[L], go), lerp(.5, PY, up) - (PY - .5) * dn, 0); lab.bub = u < .92; });
    if (k === 6) {
      recvGlow.visible = u > .7 || D.result === 'blocked'; lab.res = u > .55;
      if (D.result === 'blocked') { packet.visible = true; packet.position.set(X[0], 1 + Math.sin(clock * 3) * .05, 0);
        wall.visible = true; recvGlow.visible = false; lab.res = u > .2; }
      else { const up = ease((u - .05) / .18), go = ease((u - .25) / .38), dn = ease((u - .65) / .14);
        packet.visible = dn < 1; packet.position.set(lerp(X[0], X[L], go), lerp(.6, PY, up) - (PY - .6) * dn, 0);
        packet.rotation.set(reduce ? 0 : clock, reduce ? 0 : clock * 1.3, 0); lab.pkt = packet.visible && up > .5; }
    }
    if (k === 0 && !reduce) nodeMats.forEach((m, i) => m.emissive.setHex(Math.sin(clock * 2 - i) > .6 ? 0x123a7a : 0));
    else nodeMats.forEach(m => m.emissive.setHex(0));

    D.nodes.forEach((_, i) => place(nodeL[i], X[i], -.95, 0, true));
    place(eveL, eve.position.x, 2.1, 0, eve.visible); place(pubL, 0, PY + .35, 0, k >= 5);
    L3.forEach(o => { place(tagL[o.j], mid(o.j), -.8 + o.hgt + .45, -.9, lab.tag); place(keyL[o.j], mid(o.j), 1.5, 0, lab.key); });
    relays.forEach((_, i) => place(bubL[i], bub[i].position.x, bub[i].position.y + .5, 0, lab.bub && bub[i].visible));
    place(pktL, packet.position.x, packet.position.y + .55, 0, lab.pkt);
    place(resL, D.result === 'blocked' ? X[0] : X[L], 1.75, 0, lab.res);
    r.render(scene, cam);
  }
  return { draw, dispose() { ro.disconnect(); r.dispose(); r.forceContextLoss(); r.domElement.remove(); labels.forEach(d => d.remove()); } };
}
})();
</script>"""


def network3d_html(net, statuses, message, eve_link, correct, ignore):
    d = network_data(net, statuses, message, eve_link, correct, ignore)
    cards = "".join(f'<section class="qks-step"><div class="qks-card"><h3>{h}</h3><div class="qkn-p">{b}</div></div></section>'
                    for h, b in _cards(d))
    # "<" escaped so a typed message can never put a tag into the script
    blob = json.dumps(d).replace("<", "\\u003c")
    return (NET_CSS + '<div id="qkn"><div class="qks-stage"><div class="qks-rail" aria-label="Steps"></div>'
            '<div class="qkn-hint">Scroll to play the run · drag to turn the view</div>'
            '<div class="qks-fallback">The 3-D view needs an internet connection (three.js). The cards still show the run.</div>'
            '</div><div class="qks-steps">' + cards + '</div></div>' + NET_JS.replace("__DATA__", blob))
