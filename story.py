"""Beginner story layer: chapter order, plain-language intros, the 3-D intro film and chapter transitions."""
import json

# (tab label, short title, one-line teaser shown on the transition card)
CHAPTERS = [
    (":material/school: Start here", "Start here", "Secret messages, keys, light and spies, from zero."),
    (":material/key: BB84", "BB84", "The first quantum key recipe, one photon at a time."),
    (":material/monitoring: QBER study", "QBER study", "Errors happen. Was it noise, or a spy?"),
    (":material/hub: B92 & E91", "B92 & E91", "Two other recipes: fewer photon types, and twin photons."),
    (":material/lan: Secure network", "Secure network", "Use the keys to send a real message across a network."),
    (":material/casino: Randomness", "Randomness", "Where the random bits come from, and how to test them."),
    (":material/fact_check: Record", "Record", "What this simulation does and does not model."),
]
TAB_NAMES = [c[0] for c in CHAPTERS]

# "In plain words" box at the top of each chapter after Start here: (one-line summary, details + what to try)
INTROS = {
    1: ("BB84 is the first recipe for making a secret key with light (Bennett and Brassard, 1984).",
        "- **Alice** sends Bob single photons. Each photon carries one bit (0 or 1) in its polarisation.\n"
        "- Both pick a random **filter** (called a **basis**): **+** or **×**. Only Alice knows hers; only Bob knows his.\n"
        "- Afterwards they say *which filter* they used (never the bit) and keep only the photons where the filters "
        "matched. This is **sifting**.\n"
        "- They compare a few kept bits in public. The share that disagree is the **QBER** "
        "(Quantum Bit Error Rate).\n\n"
        "**Try this:** leave *Eve taps this fraction* at 0 and look at the QBER (it should be 0 %). Then set it to "
        "1.0: about a quarter of the checked bits turn red, and the key is thrown away."),
    2: ("Errors can come from a bad cable (noise) or from a spy (Eve). This chapter shows how to tell which.",
        "- **QBER** = wrong bits ÷ compared bits. Above **11 %** no safe key is possible, so the key is dropped.\n"
        "- **Noise** is the cable's normal fault rate. We measure it first with no spy: the **baseline**.\n"
        "- If today's errors are clearly above the baseline, the extra must come from someone measuring "
        "the photons. A **p-value** below 1 % means \"noise alone almost never does this\".\n\n"
        "**Try this:** set *Link's usual noise* to 3 % and *Eve taps* to 0: green. Raise *Eve taps* to 0.2: "
        "the QBER is still under 11 %, yet the test catches her. The graphs at the bottom are optional extras."),
    3: ("Two other ways to make a key with quantum physics, compared with BB84.",
        "- **B92** (Bennett, 1992) uses only **two** photon types. Bob keeps a bit only when his result rules out "
        "one of them, so he keeps fewer bits (about 25 %).\n"
        "- **E91** (Ekert, 1991) uses **entangled** photon pairs: twins that always give matching answers when "
        "measured the same way. One twin goes to Alice, one to Bob.\n"
        "- E91 catches Eve with a **Bell test** (the **CHSH** number S, named after Clauser, Horne, Shimony and "
        "Holt). Untouched twins give S ≈ 2.83. If anyone measured them, S drops to 2 or below.\n\n"
        "**Try this:** move *Eve taps this fraction* to 1.0 and watch both protocols raise the alarm."),
    4: ("Now the keys do a real job: they lock a message that travels through several stations.",
        "- Each pair of neighbouring stations (a **link**) runs BB84 to make its own key.\n"
        "- A **relay** (trusted node) passes the key along by announcing *left key XOR right key*. "
        "**XOR** compares two bits: same → 0, different → 1.\n"
        "- The message is locked with a **one-time pad**: message XOR key. Only someone with the same key "
        "can unlock it.\n\n"
        "**Try this:** type any message and watch the animation. Then pick a link for the *Attacker (Eve)* and "
        "press **Replay**: the alarm blocks the message before anything leaks."),
    5: ("Every key starts as random bits. If they are predictable, the lock is useless.",
        "- A **QRNG** (Quantum Random Number Generator) measures a photon that is exactly half-way between two "
        "answers, so each result is a true 50/50 coin toss.\n"
        "- Four quick tests check the bits look random: equal 0s and 1s, normal streaks, all patterns equally "
        "common, and no bit predicting the next.\n\n"
        "**Try this:** set *Source tilt* above about 2°. The generator now prefers one answer and the tests fail."),
    6: ("The honest small print: what is modelled, what is not, and how to repeat any run.",
        "- Everything here is a **simulation** on a computer, not real optical hardware.\n"
        "- The same **seed** (in the left sidebar) always gives the same result, so any run can be repeated.\n"
        "- Download the run record to keep the exact settings and results."),
}

START_MD = [
    ("1. The problem: sending a secret",
     "Every day you send things that should stay private: passwords, bank details, messages. They travel "
     "through cables and Wi-Fi that other people can tap. So we **encrypt** them: scramble the message so that "
     "only the right person can unscramble it.\n\n"
     "The scrambling needs a **key**: a long list of random 0s and 1s that only the sender and receiver know. "
     "The strongest lock of all, the **one-time pad**, is simple: line up the message bits with the key bits and "
     "flip each message bit wherever the key has a 1 (this is called **XOR**). The receiver does the same with "
     "the same key and gets the message back. If the key is truly random, as long as the message, secret and "
     "used only once, nobody can break it, not even with a supercomputer."),
    ("2. The hard part: sharing the key",
     "Alice and Bob live far apart. If Alice sends the key as an ordinary signal, a spy (always called **Eve**, "
     "from *eavesdropper*) can copy it silently. Ordinary signals can be copied perfectly, and nobody can tell "
     "a copy was made.\n\n"
     "Today's internet hides keys with maths problems that are very hard to solve. Big quantum computers are "
     "expected to solve some of those problems, so researchers want a way to share keys that rests on **physics** "
     "instead. That is **QKD**: **Quantum Key Distribution**."),
    ("3. The idea: put each bit on a single photon",
     "Light is made of tiny packets of energy called **photons**. Light also has a direction it wiggles in, "
     "called **polarisation**. We use four directions:\n\n"
     "| Filter (basis) | bit 0 | bit 1 |\n|---|---|---|\n| **+** (straight) | `|` vertical | `—` horizontal |\n"
     "| **×** (diagonal) | `/` diagonal | `\\` other diagonal |\n\n"
     "To read a photon you pass it through a **filter** (physicists say **basis**).\n"
     "- **Right filter:** you read the bit exactly.\n"
     "- **Wrong filter:** the answer is a coin toss, 50/50, **and the photon is changed** to match the filter.\n\n"
     "That second rule is the heart of everything: **you cannot look at a photon without risking changing it**, "
     "and you cannot copy an unknown photon first (the **no-cloning** rule)."),
    ("4. Why the spy gets caught",
     "Eve does not know which filter Alice used, so she must guess. Half the time she guesses wrong and changes "
     "the photon. Later Alice and Bob compare a small sample of their bits in public. If Eve was listening, about "
     "**1 in 4** of the compared bits disagree. The share of disagreeing bits is the **QBER** (Quantum Bit Error "
     "Rate). If it is above **11 %**, they throw the key away and try again. Eve learns nothing useful and Alice's "
     "message is never sent with a bad key."),
    ("5. Who is who",
     "| Name | Role |\n|---|---|\n| **Alice** | the sender: makes photons and sends them |\n"
     "| **Bob** | the receiver: measures the photons |\n| **Eve** | the eavesdropper (spy) on the line |\n"
     "| **Relay** | a middle station that passes keys along a long network; it must be trusted |\n"
     "| **Quantum channel** | the optical fibre that carries the photons |\n"
     "| **Public channel** | the normal internet, where Alice and Bob talk openly (anyone can listen, nobody "
     "can change it) |"),
    ("6. Every short form used in this lab",
     "| Short form | Stands for | In one line |\n|---|---|---|\n"
     "| **QKD** | Quantum Key Distribution | sharing a secret key using single photons |\n"
     "| **BB84** | Bennett and Brassard, 1984 | the first QKD recipe, with 4 photon types |\n"
     "| **B92** | Bennett, 1992 | a QKD recipe with only 2 photon types |\n"
     "| **E91** | Ekert, 1991 | a QKD recipe using entangled (twin) photons |\n"
     "| **QBER** | Quantum Bit Error Rate | share of compared bits that disagree |\n"
     "| **CHSH** | Clauser, Horne, Shimony, Holt | the Bell test that proves twins are still entangled |\n"
     "| **S** | the CHSH score | above 2 = still quantum, 2 or below = someone measured |\n"
     "| **QRNG** | Quantum Random Number Generator | random bits from measuring photons |\n"
     "| **XOR** | exclusive OR | same bits give 0, different bits give 1 |\n"
     "| **OTP** | One-Time Pad | message XOR key: the unbreakable lock |\n"
     "| **EC** | Error Correction | fixing the few bits noise flipped |\n"
     "| **PA** | Privacy Amplification | shrinking the key so Eve's scraps of knowledge vanish |\n"
     "| **p-value** | probability value | how likely a result is by chance alone |\n"
     "| **+ / ×** | the two filters (bases) | straight and diagonal |"),
    ("7. What we use to build this",
     "- **Python**: the programming language everything is written in.\n"
     "- **NumPy**: a Python library for fast maths on long lists of numbers. It plays the role of the photons: it "
     "picks random bits and filters and applies the rule of quantum physics for each measurement "
     "(the **Born rule**: chance of reading 0 = cos²(photon angle − filter angle)).\n"
     "- **Streamlit**: turns the Python program into this website, with sliders and buttons.\n"
     "- **Matplotlib**: draws the graphs. **three.js**: draws the 3-D film at the top of this page.\n\n"
     "This is a **simulation**: no real lasers or fibres. It follows the same rules of physics, so it shows what "
     "real QKD does and why it is secure."),
    ("8. Your route through the lab",
     "| Chapter | You will see |\n|---|---|\n"
     + "".join(f"| **{c[1]}** | {c[2]} |\n" for c in CHAPTERS[1:])),
]

INTRO_HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<style>
:root{--navy:#0B3D91;--deep:#061E4A;--sky:#3BA7F2;--aqua:#7FE7D6;--mist:#E8F6FF;--ink:#0A2540;--muted:#4A6283;--line:#C5E2F5}
*{box-sizing:border-box}
body{margin:0;font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif;color:var(--ink);background:transparent}
.wrap{background:#fff;border:1px solid var(--line);border-radius:18px;padding:14px;box-shadow:0 4px 18px -10px rgba(11,61,145,.35)}
.top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:10px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1px solid transparent;background:var(--mist);color:var(--muted);border-radius:999px;padding:5px 11px;font-weight:600;font-size:12px;font-family:inherit;cursor:pointer;transition:background .2s,color .2s}
.chip:hover{border-color:var(--line)}
.chip.on{background:var(--navy);color:#fff}
.chip.done{color:var(--navy)}
.ctl{display:flex;gap:6px}
.ctl button{border:1px solid var(--line);background:#fff;color:var(--navy);border-radius:10px;padding:6px 12px;font-weight:600;font-size:13px;font-family:inherit;cursor:pointer}
.ctl button.main{background:var(--navy);color:#fff;border-color:var(--navy);min-width:74px}
.ctl button:hover{border-color:var(--sky)}
button:focus-visible{outline:2px solid var(--sky);outline-offset:2px}
.stage{position:relative;height:min(380px,62vw);min-height:240px;border-radius:14px;overflow:hidden;background:radial-gradient(120% 90% at 50% 40%,#0E3C86 0%,var(--deep) 70%)}
canvas{display:block;width:100%;height:100%}
.lbl{position:absolute;transform:translate(-50%,-50%);font-size:12px;font-weight:700;color:#fff;white-space:nowrap;pointer-events:none;transition:opacity .35s;text-shadow:0 1px 6px rgba(0,0,0,.5)}
.lbl small{display:block;font-weight:500;color:#9FC9F2;font-size:11px;text-align:center}
.lbl.eve{color:#FFB4AE}
#meter{position:absolute;left:16px;top:14px;width:230px;background:rgba(6,30,74,.85);border:1px solid rgba(159,201,242,.3);border-radius:12px;padding:10px 12px;color:#fff;font-size:12px;opacity:0;transition:opacity .4s}
#meter .bar{position:relative;height:10px;background:rgba(255,255,255,.12);border-radius:6px;margin-top:8px;overflow:hidden}
#meter .fill{position:absolute;inset:0 auto 0 0;width:0;background:#E5534B;border-radius:6px}
#meter .lim{position:absolute;top:0;bottom:0;left:44%;border-left:2px dashed #fff}
#meter b{font-variant-numeric:tabular-nums}
@media (max-width:560px){#meter{left:8px;right:8px;top:auto;bottom:8px;width:auto;padding:6px 10px}}
#fallback{position:absolute;inset:0;display:none;align-items:center;justify-content:center;color:#CFE8FB;font-size:14px;padding:20px;text-align:center}
.cap{padding:14px 4px 2px;min-height:118px}
.cap h3{margin:0 0 6px;font-size:20px;letter-spacing:-.01em;color:var(--navy)}
.cap p{margin:0;font-size:15.5px;line-height:1.55;max-width:75ch}
.cap code{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:13px;background:var(--mist);border-radius:6px;padding:2px 6px;color:var(--ink);display:inline-block;margin-top:8px}
.prog{height:3px;background:var(--mist);border-radius:3px;margin-top:10px;overflow:hidden}
.prog i{display:block;height:100%;width:0;background:var(--sky)}
</style></head><body>
<div class="wrap">
  <div class="top"><div class="chips" id="chips"></div>
    <div class="ctl"><button id="back" aria-label="Previous scene">Back</button><button class="main" id="play">Pause</button><button id="next" aria-label="Next scene">Next</button><button id="again">Replay</button></div></div>
  <div class="stage" id="stage"><div id="fallback">The 3-D view could not load (it needs an internet connection for three.js). The captions below tell the same story.</div>
    <div id="meter">Errors Bob finds in the sample: <b id="mv">0 %</b><div class="bar"><div class="fill" id="mf"></div><div class="lim"></div></div><div style="margin-top:6px;color:#9FC9F2">dashed line = 11 % limit</div></div>
  </div>
  <div class="cap" aria-live="polite"><h3 id="ct"></h3><p id="cp"></p></div>
  <div class="prog"><i id="pg"></i></div>
</div>
<script type="module">
const SCENES = __SCENES__;
const DUR = 8, N = SCENES.length, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = id => document.getElementById(id);
let t = 0, playing = true, last = null, visible = true, three = null;

const chips = $('chips');
SCENES.forEach((s, i) => { const b = document.createElement('button'); b.className = 'chip'; b.textContent = (i + 1) + ' ' + s.chip;
  b.onclick = () => { t = i * DUR + .01; playing = true; sync(); }; chips.appendChild(b); });
$('play').onclick = () => { if (t >= N * DUR - .01) t = 0; playing = !playing; sync(); };
$('back').onclick = () => { t = Math.max(0, (Math.floor(t / DUR) - 1) * DUR + .01); sync(); };
$('next').onclick = () => { t = Math.min(N * DUR - .01, (Math.floor(t / DUR) + 1) * DUR + .01); sync(); };
$('again').onclick = () => { t = 0; playing = true; sync(); };
let shown = -1;
function sync() {
  const k = Math.min(N - 1, Math.floor(t / DUR));
  if (k !== shown) { shown = k; $('ct').textContent = SCENES[k].title; $('cp').innerHTML = SCENES[k].text;
    [...chips.children].forEach((c, i) => { c.className = 'chip' + (i === k ? ' on' : i < k ? ' done' : ''); }); }
  $('play').textContent = playing ? 'Pause' : 'Play';
  $('pg').style.width = (100 * t / (N * DUR)) + '%';
}
new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe($('stage'));
document.addEventListener('visibilitychange', () => { last = null; });

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const POL = { '|': Math.PI / 2, '—': 0, '/': Math.PI / 4, '\\': 3 * Math.PI / 4 };
const SEQ = ['|', '/', '—', '\\', '|', '/'];        // Alice's photons
const BOBF = ['+', '+', '×', '+', '×', '×'];        // Bob's filter per photon (filters scene)
const EVEHIT = [false, true, false, true, false, false];  // photons Eve changes (spy scene)

function frame(now) {
  if (last != null && playing && visible) { t += (now - last) / 1000; if (t >= N * DUR) { t = N * DUR - .001; playing = false; } }
  last = now;
  sync();
  if (three) three.draw(t, now / 1000);
  requestAnimationFrame(frame);
}

try {
  const T = await import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js');
  three = build(T);
} catch (e) { $('fallback').style.display = 'flex'; }
requestAnimationFrame(frame);

function build(T) {
  const stage = $('stage');
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(2, devicePixelRatio)); stage.prepend(r.domElement);
  const scene = new T.Scene();
  const cam = new T.PerspectiveCamera(38, 2, .1, 100);
  scene.add(new T.AmbientLight(0xffffff, .55));
  const dl = new T.DirectionalLight(0xffffff, 1.1); dl.position.set(3, 6, 8); scene.add(dl);
  const C = { navy: 0x0B3D91, sky: 0x3BA7F2, aqua: 0x7FE7D6, red: 0xE5534B, amber: 0xF0A040, white: 0xffffff, bob: 0x12489F };

  function station(x, color) {
    const g = new T.Group();
    const m = new T.Mesh(new T.BoxGeometry(2, 1, 1), new T.MeshStandardMaterial({ color, roughness: .45, metalness: .1 }));
    g.add(m); g.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), new T.LineBasicMaterial({ color: C.aqua, transparent: true, opacity: .7 })));
    g.position.x = x; scene.add(g); return g;
  }
  station(-5, C.navy); station(5, C.bob);
  const fibre = new T.Mesh(new T.CylinderGeometry(.035, .035, 8, 12), new T.MeshBasicMaterial({ color: C.sky, transparent: true, opacity: .55 }));
  fibre.rotation.z = Math.PI / 2; scene.add(fibre);

  const eve = new T.Group();
  const eveBody = new T.Mesh(new T.OctahedronGeometry(.42), new T.MeshStandardMaterial({ color: C.red, roughness: .35, emissive: 0x5a0d09 }));
  const eveRing = new T.Mesh(new T.TorusGeometry(.62, .025, 8, 48), new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .6 }));
  eve.add(eveBody, eveRing); eve.position.set(0, 1.9, 0); scene.add(eve);
  const tap = new T.Mesh(new T.CylinderGeometry(.02, .02, 1.5, 8), new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .5 }));
  tap.position.set(0, 1.05, 0); scene.add(tap);

  const msg = new T.Mesh(new T.BoxGeometry(.7, .45, .08), new T.MeshStandardMaterial({ color: C.white, roughness: .6 }));
  scene.add(msg);
  // key bits: cubes above both stations, travelling copies and Eve's ghost copies
  const KEY = [1, 0, 1, 1, 0, 0, 1, 0];
  const cube = new T.BoxGeometry(.26, .26, .26);
  const bitMat = b => new T.MeshStandardMaterial({ color: b ? C.aqua : 0x5B7FBF, emissive: b ? 0x1f5f55 : 0x0a1f45 });
  const mkRow = () => KEY.map(b => { const m = new T.Mesh(cube, bitMat(b)); scene.add(m); return m; });
  const keyA = mkRow(), keyB = mkRow(), keyT = mkRow();
  const ghost = KEY.map(() => { const m = new T.Mesh(cube, new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .55 })); scene.add(m); return m; });

  function photon() {
    const g = new T.Group();
    const core = new T.Mesh(new T.SphereGeometry(.17, 24, 16), new T.MeshBasicMaterial({ color: C.sky }));
    const halo = new T.Mesh(new T.SphereGeometry(.34, 24, 16), new T.MeshBasicMaterial({ color: C.sky, transparent: true, opacity: .22 }));
    const bar = new T.Mesh(new T.BoxGeometry(.62, .06, .06), new T.MeshBasicMaterial({ color: C.white }));
    g.add(halo, core, bar); g.userData = { core, halo, bar }; scene.add(g); return g;
  }
  const ph = SEQ.map(photon);
  const tint = (p, c) => { p.userData.core.material.color.setHex(c); p.userData.halo.material.color.setHex(c); };

  const filt = new T.Group();
  filt.add(new T.Mesh(new T.TorusGeometry(.55, .045, 10, 48), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 })));
  const fx = new T.Group(); [0, Math.PI / 2].forEach(a => { const s = new T.Mesh(new T.BoxGeometry(.9, .05, .05), new T.MeshBasicMaterial({ color: C.aqua })); s.rotation.z = a; fx.add(s); });
  filt.add(fx); filt.position.set(3.4, 0, 0); filt.rotation.y = -.5; scene.add(filt);

  const lock = new T.Group();
  const shackle = new T.Mesh(new T.TorusGeometry(.28, .06, 10, 32, Math.PI), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 }));
  shackle.position.y = .28;
  lock.add(shackle, new T.Mesh(new T.BoxGeometry(.75, .55, .25), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 })));
  lock.position.set(0, 1.7, 0); scene.add(lock);

  // HTML labels projected from 3-D points
  const labels = {};
  function label(id, html, cls) { const d = document.createElement('div'); d.className = 'lbl ' + (cls || ''); d.innerHTML = html; stage.appendChild(d); labels[id] = d; }
  label('a', 'Alice<small>sender</small>'); label('b', 'Bob<small>receiver</small>'); label('e', 'Eve<small>eavesdropper</small>', 'eve');
  label('f', '<small>optical fibre</small>'); label('flt', 'filter +');
  const v = new T.Vector3();
  function place(id, x, y, z, on) {
    const d = labels[id]; d.style.opacity = on ? 1 : 0; if (!on) return;
    v.set(x, y, z).project(cam);
    d.style.left = ((v.x + 1) / 2 * stage.clientWidth) + 'px'; d.style.top = ((1 - v.y) / 2 * stage.clientHeight) + 'px';
  }

  function resize() { const w = stage.clientWidth, h = stage.clientHeight; r.setSize(w, h, false); cam.aspect = w / h;
    // keep both stations (x = ±6.2) in view at any width
    cam.fov = Math.max(38, 2 * Math.atan(6.4 / (9.6 * cam.aspect)) * 180 / Math.PI); cam.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(stage); resize();

  const show = (o, s) => { o.visible = s > .01; o.scale.setScalar(Math.max(.001, s)); };
  const lerp = (a, b, x) => a + (b - a) * x;
  const travel = (i, u, start, len) => clamp((u - start - i * .09) / len);

  return { draw(tt, clock) {
    const k = Math.min(N - 1, Math.floor(tt / DUR)), u = (tt - k * DUR) / DUR, end = k === N - 1 ? ease(u) : 0;
    const drift = reduce ? 0 : Math.sin(clock * .25) * .9;
    cam.position.set(drift, 2.2 + end * .6, 9.2 + end * 1.2); cam.lookAt(0, .6, 0);

    show(eve, 0); tap.visible = false; show(msg, 0); show(filt, 0); show(lock, 0);
    keyA.concat(keyB, keyT, ghost).forEach(m => show(m, 0)); ph.forEach(p => show(p, 0));
    $('meter').style.opacity = 0;
    const rows = s => KEY.forEach((b, i) => { show(keyA[i], s); keyA[i].position.set(-6.05 + i * .3, 1.0, 0);
      show(keyB[i], s); keyB[i].position.set(3.95 + i * .3, 1.0, 0); });

    if (k === 0) {            // a secret message travels; anything on the wire can be copied
      show(msg, 1); msg.position.set(lerp(-5, 5, ease((u - .15) / .55)), .95, 0); msg.rotation.set(0, 0, 0); msg.material.color.setHex(C.white);
    } else if (k === 1) {     // XOR with the key scrambles, the same key unscrambles
      const x = ease((u - .3) / .45), scr = x > 0 && x < 1;
      rows(ease(u / .2));
      show(msg, 1); msg.position.set(lerp(-5, 5, x), 1.55, 0);
      msg.rotation.set(scr && !reduce ? clock * 3 : 0, scr && !reduce ? clock * 2 : 0, 0); msg.material.color.setHex(scr ? C.amber : C.white);
    } else if (k === 2) {     // sending the key the ordinary way: Eve copies it silently
      show(eve, ease(u / .2)); tap.visible = u > .15;
      KEY.forEach((b, i) => { const x = travel(i, u, .15, .5), g = clamp((x - .5) * 3);
        show(keyA[i], 1); keyA[i].position.set(-6.05 + i * .3, 1.0, 0);
        show(keyT[i], x > 0 && x < 1 ? 1 : 0); keyT[i].position.set(lerp(-4, 4, x), 0, 0);
        show(ghost[i], x > .5 ? 1 : 0); ghost[i].position.set(lerp(0, -1.05 + i * .3, g), lerp(0, 2.6, g), 0);
        show(keyB[i], x >= 1 ? 1 : 0); keyB[i].position.set(3.95 + i * .3, 1.0, 0); });
    } else if (k === 3) {     // single photons carry the bits in their polarisation
      SEQ.forEach((s, i) => { const x = travel(i, u, .1, .45), p = ph[i];
        show(p, x > 0 && x < 1 ? 1 : 0); tint(p, C.sky); p.position.set(lerp(-4, 4, x), 0, 0); p.userData.bar.rotation.z = POL[s]; });
    } else if (k === 4) {     // right filter reads exactly; wrong filter = coin toss and a changed photon
      show(filt, 1);
      SEQ.forEach((s, i) => { const x = travel(i, u, .05, .5), p = ph[i], plus = BOBF[i] === '+';
        const right = plus === (s === '|' || s === '—');
        const out = right ? s : (plus ? (i % 2 ? '|' : '—') : (i % 2 ? '/' : '\\'));
        show(p, x > 0 && x < 1 ? 1 : 0); p.position.set(lerp(-4, 4.6, x), 0, 0);
        const after = p.position.x > 3.4; p.userData.bar.rotation.z = POL[after ? out : s]; tint(p, after ? (right ? C.aqua : C.amber) : C.sky);
        if (x > 0 && x < 1) { fx.rotation.z = plus ? 0 : Math.PI / 4; labels.flt.textContent = 'Bob’s filter ' + BOBF[i]; } });
    } else if (k === 5) {     // Eve measures with guessed filters, changes some photons, errors appear
      show(eve, 1); tap.visible = true;
      SEQ.forEach((s, i) => { const x = travel(i, u, .05, .45), p = ph[i], hit = EVEHIT[i] && x > .5;
        show(p, x > 0 && x < 1 ? 1 : 0); p.position.set(lerp(-4, 4, x), x > .44 && x < .56 ? Math.sin((x - .44) / .12 * Math.PI) * .9 : 0, 0);
        p.userData.bar.rotation.z = POL[s] + (hit ? Math.PI / 4 : 0); tint(p, hit ? C.red : C.sky); });
      const m = ease((u - .6) / .3);
      $('meter').style.opacity = u > .55 ? 1 : 0; $('mv').textContent = Math.round(m * 25) + ' %';
      $('mf').style.width = (m * 100) + '%';   // bar spans 0–25 %, so the 11 % line sits at 44 %
    } else {                  // QKD: both hold the same key
      const s = ease(u / .35); show(lock, s); lock.rotation.y = reduce ? 0 : clock * .6; rows(s);
    }
    if (!reduce) { eveRing.rotation.x = clock * 1.2; eveBody.rotation.y = clock; }
    place('a', -5, -.95, 0, true); place('b', 5, -.95, 0, true); place('e', 0, 2.75, 0, eve.visible);
    place('f', -1.8, -.4, 0, k === 3); place('flt', 3.4, -.95, 0, k === 4);
    r.render(scene, cam);
  } };
}
</script></body></html>"""

SCENES = [
    dict(chip="A secret", title="Alice wants to send Bob a secret",
         text="A message on the internet travels through cables and Wi-Fi that anyone can tap. "
              "Whatever goes over the wire can be <b>copied</b> without anyone noticing."),
    dict(chip="A key", title="Lock it with a key",
         text="A <b>key</b> is a random list of 0s and 1s that only Alice and Bob know. Mixing the message with it "
              "(<b>XOR</b>: flip the bit wherever the key has a 1) scrambles it; the same key unscrambles it."
              "<br><code>message 0100 1101 &nbsp;XOR&nbsp; key 1011 0010 &nbsp;=&nbsp; scrambled 1111 1111</code>"),
    dict(chip="The problem", title="But how do they share the key?",
         text="If Alice sends the key as an ordinary signal, <b>Eve</b> (the eavesdropper) can copy every bit on "
              "the way. Alice and Bob would never know, and Eve could read every message."),
    dict(chip="Photons", title="Send each bit on a single photon",
         text="A <b>photon</b> is the smallest packet of light. Light also wiggles in a direction, its "
              "<b>polarisation</b>, shown by the white bar: <b>|</b> or <b>—</b> on the straight (+) setting, "
              "<b>/</b> or <b>\\</b> on the diagonal (×) setting. The direction holds the bit."),
    dict(chip="Filters", title="Reading a photon needs the right filter",
         text="Bob reads each photon through a <b>filter</b> (+ or ×). <b style='color:#0F7B6C'>Right filter</b> "
              "(photon turns aqua): he reads the exact bit. <b style='color:#C26A12'>Wrong filter</b> (amber): the "
              "result is a coin toss <b>and the photon is changed</b>. Nobody can copy an unknown photon first."),
    dict(chip="Spy caught", title="A spy leaves fingerprints",
         text="Eve must guess filters too, so she changes some photons (<b style='color:#C2362F'>red</b>). "
              "Alice and Bob compare a small sample in public: about <b>1 in 4</b> bits disagree. Above "
              "<b>11 %</b> they throw the key away. Eve gains nothing."),
    dict(chip="QKD", title="That is Quantum Key Distribution (QKD)",
         text="Alice and Bob end up with the <b>same secret key</b>, and physics guarantees a spy would have been "
              "noticed. The next chapters show exactly how: <b>BB84</b> first, photon by photon."),
]


def intro_html():
    return INTRO_HTML.replace("__SCENES__", json.dumps(SCENES).replace("</", "<\\/"))


# Chapter change: a navy card sweeps across while Streamlit swaps the tab, then the page is back at the top.
# Runs in the main page (st.html with JavaScript); one click listener for every "next chapter" button.
TRANSITION_JS = """<script>
(() => {
  if (window.__qkChapters) return; window.__qkChapters = true;
  const CH = __CH__;
  const css = document.createElement('style');
  css.textContent = `
  #qk-wipe{position:fixed;inset:0;z-index:999999;background:#0B3D91;color:#fff;display:flex;flex-direction:column;
    justify-content:center;padding:0 9vw;font-family:'Plus Jakarta Sans',system-ui,sans-serif;pointer-events:none;
    clip-path:inset(0 0 0 100%)}
  #qk-wipe .n{font-size:15px;font-weight:600;color:#7FE7D6;margin-bottom:8px}
  #qk-wipe .t{font-size:clamp(34px,6vw,72px);font-weight:800;letter-spacing:-.03em;line-height:1.05}
  #qk-wipe .s{font-size:18px;color:#CFE8FB;margin-top:12px;max-width:40ch}
  #qk-wipe .beam{position:absolute;left:0;right:0;top:72%;height:2px;background:linear-gradient(90deg,transparent,#3BA7F2 30%,#3BA7F2 70%,transparent);opacity:.5}
  #qk-wipe .ph{position:absolute;top:72%;left:0;width:16px;height:16px;margin:-7px 0 0 -8px;border-radius:50%;background:#7FE7D6;
    box-shadow:0 0 0 6px rgba(127,231,214,.18),0 0 24px 6px rgba(59,167,242,.55)}`;
  document.head.appendChild(css);
  const toTop = () => [document.scrollingElement, document.querySelector('[data-testid="stMain"]'),
    document.querySelector('[data-testid="stAppViewContainer"]')].forEach(el => el && el.scrollTo({ top: 0 }));
  document.addEventListener('click', e => {
    const host = e.target.closest('[class*="st-key-nextch_"]');
    if (!host || !e.target.closest('button')) return;
    const i = +[...host.classList].find(c => c.startsWith('st-key-nextch_')).split('_').pop();
    const c = CH[i]; if (!c) return;
    document.getElementById('qk-wipe')?.remove();
    const w = document.createElement('div'); w.id = 'qk-wipe'; w.setAttribute('aria-hidden', 'true');
    // built with DOM calls: Streamlit drops a script that contains HTML tag strings
    [['n', `Chapter ${i + 1} of ${CH.length}`], ['t', c[0]], ['s', c[1]], ['beam', ''], ['ph', '']].forEach(([k, txt]) => {
      const d = document.createElement('div'); d.className = k; d.textContent = txt; w.appendChild(d); });
    document.body.appendChild(w);
    const r = matchMedia('(prefers-reduced-motion: reduce)').matches, t0 = performance.now();
    const inn = r ? w.animate([{ opacity: 0, clipPath: 'inset(0)' }, { opacity: 1, clipPath: 'inset(0)' }], { duration: 150, fill: 'forwards' })
                  : w.animate([{ clipPath: 'inset(0 0 0 100%)' }, { clipPath: 'inset(0 0 0 0%)' }], { duration: 480, easing: 'cubic-bezier(0.16,1,0.3,1)', fill: 'forwards' });
    if (!r) w.querySelector('.ph').animate([{ transform: 'translateX(0)' }, { transform: 'translateX(100vw)' }], { duration: 1300, easing: 'cubic-bezier(0.45,0,0.2,1)', fill: 'forwards' });
    const ready = () => document.querySelectorAll('[data-testid="stTab"]')[i]?.getAttribute('aria-selected') === 'true';
    const out = () => {
      toTop();
      const o = r ? w.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' })
                  : w.animate([{ clipPath: 'inset(0 0 0 0%)' }, { clipPath: 'inset(0 100% 0 0)' }], { duration: 420, easing: 'cubic-bezier(0.7,0,0.84,0)', fill: 'forwards' });
      o.onfinish = () => w.remove();
    };
    const wait = () => (ready() && performance.now() - t0 > (r ? 350 : 1150)) || performance.now() - t0 > 5000 ? out() : setTimeout(wait, 60);
    inn.finished.then(wait);
  }, true);
})();
</script>"""


def transition_js():
    return TRANSITION_JS.replace("__CH__", json.dumps([[c[1], c[2]] for c in CHAPTERS]))
