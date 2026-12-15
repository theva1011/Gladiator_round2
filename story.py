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
     "- **Matplotlib**: draws the graphs. **three.js**: draws the 3-D scroll story at the top of this page.\n\n"
     "This is a **simulation**: no real lasers or fibres. It follows the same rules of physics, so it shows what "
     "real QKD does and why it is secure."),
    ("8. Your route through the lab",
     "| Chapter | You will see |\n|---|---|\n"
     + "".join(f"| **{c[1]}** | {c[2]} |\n" for c in CHAPTERS[1:])),
]

SCENES = [
    dict(title="Alice wants to send Bob a secret",
         text="A message on the internet travels through cables and Wi-Fi that anyone can tap. "
              "Whatever goes over the wire can be <b>copied</b> without anyone noticing."),
    dict(title="Lock it with a key",
         text="A <b>key</b> is a random list of 0s and 1s that only Alice and Bob know. Mixing the message with it "
              "(<b>XOR</b>: flip the bit wherever the key has a 1) scrambles it; the same key unscrambles it."
              "<br><code>message 0100 1101 XOR key 1011 0010 = 1111 1111</code>"),
    dict(title="But how do they share the key?",
         text="If Alice sends the key as an ordinary signal, <b>Eve</b> (the eavesdropper) can copy every bit on "
              "the way. Alice and Bob would never know, and Eve could read every message."),
    dict(title="Send each bit on a single photon",
         text="A <b>photon</b> is the smallest packet of light. Light also wiggles in a direction, its "
              "<b>polarisation</b>, shown by the white bar: <b>|</b> or <b>—</b> on the straight (+) setting, "
              "<b>/</b> or <b>\\</b> on the diagonal (×) setting. The direction holds the bit."),
    dict(title="Reading a photon needs the right filter",
         text="Bob reads each photon through a <b>filter</b>. <b style='color:#0F7B6C'>Right filter</b> (photon "
              "turns aqua): he reads the exact bit. <b style='color:#C26A12'>Wrong filter</b> (amber): a coin toss, "
              "<b>and the photon is changed</b>. Nobody can copy an unknown photon first."),
    dict(title="A spy leaves fingerprints",
         text="Eve must guess filters too, so she changes some photons (<b style='color:#C2362F'>red</b>). "
              "Alice and Bob compare a small sample in public. Too many errors (above <b>11 %</b>) and they "
              "throw the key away. Eve gains nothing."),
    dict(title="That is Quantum Key Distribution (QKD)",
         text="Alice and Bob end up with the <b>same secret key</b>, and physics guarantees a spy would have been "
              "noticed. The next chapters show exactly how, starting with <b>BB84</b>, photon by photon."),
]

# extra controls inside a scene's card (scene index -> HTML); the script below reads them by class name
_EXTRA = {
    4: '<div class="qks-try"><span>Try it. Pick Bob\'s filter:</span>'
       '<button class="qks-pick" data-f="+" aria-pressed="false">+ straight</button>'
       '<button class="qks-pick" data-f="x" aria-pressed="false">× diagonal</button></div>'
       '<p class="qks-out" id="qks-fres">Bob is switching filters at random. Pick one to fix it.</p>',
    5: '<div class="qks-try"><label for="qks-eve">Try it. Eve listens to <b id="qks-evev">100 %</b> of photons</label>'
       '<input type="range" id="qks-eve" min="0" max="100" step="5" value="100"></div>'
       '<p class="qks-out" id="qks-eres"></p>',
    6: '<button class="qks-go">Start chapter 2: BB84 <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">'
       '<path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
       'stroke-linejoin="round"/></svg></button>',
}

SCROLLY_CSS = """<style>
#qks{position:relative;margin:6px 0 10px;--top:64px;--h:calc(100vh - 92px)}
#qks .qks-stage{position:sticky;top:var(--top);height:var(--h);border-radius:22px;overflow:hidden;
  background:radial-gradient(110% 95% at 66% 38%,#0F428F 0%,#082457 48%,#051838 100%);box-shadow:0 22px 44px -24px rgba(6,30,74,.75)}
#qks canvas{display:block;width:100%;height:100%}
#qks .qks-lbl{position:absolute;transform:translate(-50%,-50%);font-size:12.5px;font-weight:700;color:#fff;white-space:nowrap;
  pointer-events:none;transition:opacity .35s;text-shadow:0 1px 8px rgba(0,0,0,.6);text-align:center}
#qks .qks-lbl small{display:block;font-weight:500;color:#9FC9F2;font-size:11px}
#qks .qks-lbl.eve{color:#FFB4AE}
#qks .qks-rail{position:absolute;right:18px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:12px;z-index:3}
#qks .qks-rail button{width:11px;height:11px;padding:0;border-radius:50%;border:1.5px solid rgba(207,232,251,.7);background:transparent;cursor:pointer;
  transition:background .25s,transform .25s}
#qks .qks-rail button.on{background:#7FE7D6;border-color:#7FE7D6;transform:scale(1.35)}
#qks .qks-rail button:hover{border-color:#fff}
#qks .qks-meter{position:absolute;right:48px;top:18px;width:240px;background:rgba(5,24,56,.86);border:1px solid rgba(159,201,242,.3);
  border-radius:14px;padding:11px 13px;color:#fff;font-size:12.5px;opacity:0;transition:opacity .4s;z-index:2}
#qks .qks-meter .bar{position:relative;height:10px;background:rgba(255,255,255,.12);border-radius:6px;margin-top:8px;overflow:hidden}
#qks .qks-meter .fill{position:absolute;inset:0 auto 0 0;width:0;background:#7FE7D6;border-radius:6px;transition:width .3s,background .3s}
#qks .qks-meter .lim{position:absolute;top:0;bottom:0;left:44%;border-left:2px dashed #fff}
#qks .qks-meter b{font-variant-numeric:tabular-nums}
#qks .qks-meter .note{margin-top:6px;color:#9FC9F2}
#qks .qks-steps{position:relative;margin-top:calc(-1 * var(--h));padding-bottom:42vh;pointer-events:none;z-index:2}
#qks .qks-step{height:94vh;display:flex;align-items:center;padding:0 30px}
#qks .qks-card{pointer-events:auto;width:min(410px,42%);background:rgba(255,255,255,.97);color:#0A2540;border-radius:18px;padding:22px 24px;
  box-shadow:0 24px 48px -22px rgba(0,0,0,.6);opacity:.45;transform:translateY(10px) scale(.985);
  transition:opacity .35s ease-out,transform .55s cubic-bezier(.16,1,.3,1)}
#qks .qks-step.on .qks-card{opacity:1;transform:none}
#qks .qks-card h3{margin:0 0 8px;font-size:21px;line-height:1.25;letter-spacing:-.01em;color:#0B3D91}
#qks .qks-card p{margin:0;font-size:15.5px;line-height:1.6}
#qks .qks-card code{font-family:'JetBrains Mono',ui-monospace,monospace;font-size:12.5px;background:#E8F6FF;border-radius:6px;padding:3px 7px;
  display:inline-block;margin-top:10px}
#qks .qks-card.hero{background:transparent;box-shadow:none;color:#fff;width:min(560px,52%);padding:0 0 0 12px}
#qks .qks-card.hero h3{font-size:clamp(30px,4vw,52px);line-height:1.08;letter-spacing:-.03em;color:#fff;font-weight:800;margin-bottom:14px}
#qks .qks-card.hero p{font-size:17px;color:#CFE8FB;max-width:36ch}
#qks .qks-cue,#qks .qks-go{margin-top:20px;display:inline-flex;align-items:center;gap:8px;border:0;border-radius:12px;padding:11px 18px;
  font-weight:700;font-size:14.5px;line-height:1;font-family:inherit;cursor:pointer}
#qks .qks-cue{background:#7FE7D6;color:#0A2540}
#qks .qks-cue svg{animation:qksBob 1.6s ease-in-out infinite}
#qks .qks-go{background:#0B3D91;color:#fff}
#qks .qks-go:hover{background:#12489F}
#qks .qks-try{margin-top:14px;display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:14px;font-weight:600;color:#4A6283}
#qks .qks-try label{width:100%}
#qks .qks-try input[type=range]{width:100%;accent-color:#0B3D91}
#qks .qks-pick{border:1px solid #C5E2F5;background:#fff;color:#0B3D91;border-radius:10px;padding:7px 12px;font-weight:700;font-size:13.5px;line-height:1;font-family:inherit;cursor:pointer}
#qks .qks-pick[aria-pressed=true]{background:#0B3D91;border-color:#0B3D91;color:#fff}
#qks .qks-out{margin-top:10px!important;font-size:14px!important;color:#0A2540;background:#E8F6FF;border-radius:10px;padding:9px 11px}
#qks button:focus-visible,#qks input:focus-visible{outline:2px solid #3BA7F2;outline-offset:2px}
#qks .qks-fallback{position:absolute;inset:auto 0 18px 0;text-align:center;color:#9FC9F2;font-size:13px;display:none}
@keyframes qksBob{50%{transform:translateY(4px)}}
@media (max-width:760px){
  #qks{--top:56px;--h:calc(100vh - 76px)}
  #qks .qks-step{align-items:flex-end;padding:0 12px 16px;height:100vh}
  #qks .qks-step.hero-step{align-items:flex-start;padding-top:28px}
  #qks .qks-card,#qks .qks-card.hero{width:100%}
  #qks .qks-card{padding:16px 18px}
  #qks .qks-card p{font-size:14.5px}
  #qks .qks-rail{right:10px;gap:9px}
  #qks .qks-meter{right:34px;left:12px;width:auto;top:12px}
}
@media (prefers-reduced-motion: reduce){#qks .qks-card{transition:opacity .2s}#qks .qks-cue svg{animation:none}}
</style>"""

# Runs in the main page (st.html with JavaScript). It must not contain HTML tag strings: Streamlit drops such scripts.
SCROLLY_JS = r"""<script>
(() => {
const wrap = document.getElementById('qks');
if (!wrap || wrap.dataset.init) return; wrap.dataset.init = '1';
const stage = wrap.querySelector('.qks-stage'), steps = [...wrap.querySelectorAll('.qks-step')], S = steps.length;
const rail = wrap.querySelector('.qks-rail'), meter = wrap.querySelector('.qks-meter');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const scroller = () => document.querySelector('[data-testid="stMain"]') || document.scrollingElement;
let pos = 0, target = 0, mx = 0, my = 0, px = 0, py = 0, three = null, shown = -1;
let pick = null, eveF = 1;

// rail of dots: one per step, click to jump there
steps.forEach((s, k) => { const b = document.createElement('button'); b.setAttribute('aria-label', k ? 'Scene ' + k : 'Opening');
  b.onclick = () => jump(k); rail.appendChild(b); });
function jump(k) { const H = steps[0].offsetHeight || 1;
  scroller().scrollBy({ top: (k + .5 - target) * H, behavior: reduce ? 'auto' : 'smooth' }); }
wrap.querySelector('.qks-cue').onclick = () => jump(1);
wrap.querySelector('.qks-go').onclick = () => { const b = document.querySelector('.st-key-nextch_1 button'); if (b) b.click(); };

// interaction 1: Bob's filter
const fres = wrap.querySelector('#qks-fres');
wrap.querySelectorAll('.qks-pick').forEach(b => b.onclick = () => {
  pick = pick === b.dataset.f ? null : b.dataset.f;
  wrap.querySelectorAll('.qks-pick').forEach(o => o.setAttribute('aria-pressed', String(o.dataset.f === pick)));
  fres.textContent = !pick ? 'Bob is switching filters at random. Pick one to fix it.'
    : pick === '+' ? 'Filter +: the 3 straight photons (| and —) are read exactly. The 3 diagonal ones become coin tosses and are changed.'
                   : 'Filter ×: the 3 diagonal photons (/ and \\) are read exactly. The 3 straight ones become coin tosses and are changed.';
});
// interaction 2: how much Eve listens
const eve = wrap.querySelector('#qks-eve'), eres = wrap.querySelector('#qks-eres'), evev = wrap.querySelector('#qks-evev');
function eveText() {
  eveF = eve.value / 100; const q = eveF * 25, qs = q.toFixed(1).replace('.0', '') + ' %';
  evev.textContent = eve.value + ' %';
  eres.textContent = 'Errors Alice and Bob find: about ' + qs + '. ' +
    (q > 11 ? 'Above 11 %: the key is thrown away, Eve gets nothing.'
     : q > 0 ? 'Under 11 %: the simple rule misses her. The QBER study chapter shows how a baseline test still catches her.'
             : 'No spy, no extra errors: the key is kept.');
  meter.querySelector('b').textContent = qs;
  meter.querySelector('.fill').style.width = (q * 4) + '%';
  meter.querySelector('.fill').style.background = q > 11 ? '#E5534B' : '#7FE7D6';
}
eve.oninput = eveText; eveText();

// pointer parallax
wrap.addEventListener('pointermove', e => { const r = stage.getBoundingClientRect();
  mx = clamp((e.clientX - r.left) / r.width * 2 - 1, -1, 1); my = clamp((e.clientY - r.top) / r.height * 2 - 1, -1, 1); });
wrap.addEventListener('pointerleave', () => { mx = 0; my = 0; });

function measure() { const H = steps[0].offsetHeight || 1;
  // + .5: a card sits centred in the stage at the middle of its scene
  return clamp((stage.getBoundingClientRect().top - steps[0].getBoundingClientRect().top) / H + .5, .5, S - .001); }

function frame(now) {
  requestAnimationFrame(frame);
  const r = stage.getBoundingClientRect();
  if (!r.width || r.bottom < 0 || r.top > innerHeight) return;
  target = measure();
  pos = reduce ? target : pos + (target - pos) * .1;
  if (!reduce) { px += (mx - px) * .05; py += (my - py) * .05; }
  const k = Math.min(S - 1, Math.floor(target));
  if (k !== shown) { shown = k; steps.forEach((s, i) => s.classList.toggle('on', i === k));
    [...rail.children].forEach((b, i) => b.classList.toggle('on', i === k)); }
  if (three) three.draw(pos, now / 1000);
}
requestAnimationFrame(frame);

import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js').then(T => { three = build(T); })
  .catch(() => { wrap.querySelector('.qks-fallback').style.display = 'block'; });

function build(T) {
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(2, devicePixelRatio)); stage.prepend(r.domElement);
  const scene = new T.Scene(); scene.fog = new T.Fog(0x061c44, 16, 34);
  const cam = new T.PerspectiveCamera(40, 2, .1, 100);
  scene.add(new T.AmbientLight(0xffffff, .55));
  const dl = new T.DirectionalLight(0xffffff, 1.15); dl.position.set(4, 7, 8); scene.add(dl);
  const C = { navy: 0x0B3D91, sky: 0x3BA7F2, aqua: 0x7FE7D6, red: 0xE5534B, amber: 0xF0A040, white: 0xffffff, bob: 0x12489F };
  const lerp = (a, b, x) => a + (b - a) * x;
  const show = (o, s) => { o.visible = s > .01; o.scale.setScalar(Math.max(.001, s)); };

  const grid = new T.GridHelper(40, 40, 0x3BA7F2, 0x2a5aa8);
  grid.material.transparent = true; grid.material.opacity = .16; grid.position.y = -.75; scene.add(grid);

  // drifting photon field
  const NP = 520, pts = new Float32Array(NP * 3);
  for (let i = 0; i < NP; i++) { pts[i * 3] = (Math.random() - .5) * 34; pts[i * 3 + 1] = Math.random() * 12 - 2; pts[i * 3 + 2] = -Math.random() * 18 + 4; }
  const fieldGeo = new T.BufferGeometry(); fieldGeo.setAttribute('position', new T.BufferAttribute(pts, 3));
  const field = new T.Points(fieldGeo, new T.PointsMaterial({ color: C.aqua, size: .07, transparent: true, opacity: .7, depthWrite: false }));
  scene.add(field);

  function station(x, color) {
    const g = new T.Group();
    const m = new T.Mesh(new T.BoxGeometry(2, 1, 1), new T.MeshStandardMaterial({ color, roughness: .45, metalness: .15 }));
    g.add(m, new T.LineSegments(new T.EdgesGeometry(m.geometry), new T.LineBasicMaterial({ color: C.aqua, transparent: true, opacity: .75 })));
    g.position.x = x; scene.add(g); return g;
  }
  station(-5, C.navy); station(5, C.bob);
  const fibre = new T.Mesh(new T.CylinderGeometry(.035, .035, 8, 12), new T.MeshBasicMaterial({ color: C.sky, transparent: true, opacity: .6 }));
  fibre.rotation.z = Math.PI / 2; scene.add(fibre);
  const pulse = new T.Mesh(new T.SphereGeometry(.07, 12, 8), new T.MeshBasicMaterial({ color: C.aqua })); scene.add(pulse);

  const eveG = new T.Group();
  const eveBody = new T.Mesh(new T.OctahedronGeometry(.42), new T.MeshStandardMaterial({ color: C.red, roughness: .35, emissive: 0x5a0d09 }));
  const eveRing = new T.Mesh(new T.TorusGeometry(.62, .025, 8, 48), new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .6 }));
  eveG.add(eveBody, eveRing); eveG.position.set(0, 1.9, 0); scene.add(eveG);
  const tap = new T.Mesh(new T.CylinderGeometry(.02, .02, 1.5, 8), new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .5 }));
  tap.position.set(0, 1.05, 0); scene.add(tap);

  const msg = new T.Mesh(new T.BoxGeometry(.7, .45, .08), new T.MeshStandardMaterial({ color: C.white, roughness: .6 })); scene.add(msg);
  const KEY = [1, 0, 1, 1, 0, 0, 1, 0], cube = new T.BoxGeometry(.26, .26, .26);
  const bitMat = b => new T.MeshStandardMaterial({ color: b ? C.aqua : 0x5B7FBF, emissive: b ? 0x1f5f55 : 0x0a1f45 });
  const mkRow = () => KEY.map(b => { const m = new T.Mesh(cube, bitMat(b)); scene.add(m); return m; });
  const keyA = mkRow(), keyB = mkRow(), keyT = mkRow();
  const ghost = KEY.map(() => { const m = new T.Mesh(cube, new T.MeshBasicMaterial({ color: C.red, transparent: true, opacity: .55 })); scene.add(m); return m; });

  function photon() {
    const g = new T.Group();
    const core = new T.Mesh(new T.SphereGeometry(.17, 24, 16), new T.MeshBasicMaterial({ color: C.sky }));
    const halo = new T.Mesh(new T.SphereGeometry(.34, 24, 16), new T.MeshBasicMaterial({ color: C.sky, transparent: true, opacity: .22, depthWrite: false }));
    const bar = new T.Mesh(new T.BoxGeometry(.62, .06, .06), new T.MeshBasicMaterial({ color: C.white }));
    g.add(halo, core, bar); g.userData = { core, halo, bar }; scene.add(g); return g;
  }
  const POL = { '|': Math.PI / 2, '-': 0, '/': Math.PI / 4, '\\': 3 * Math.PI / 4 };
  const SEQ = ['|', '/', '-', '\\', '|', '/'], BOBF = ['+', '+', 'x', '+', 'x', 'x'];
  const ph = SEQ.map(() => photon());
  const tint = (p, c) => { p.userData.core.material.color.setHex(c); p.userData.halo.material.color.setHex(c); };
  const hero = photon(); hero.position.set(1.2, 1.6, 1);

  const filt = new T.Group();
  filt.add(new T.Mesh(new T.TorusGeometry(.55, .045, 10, 48), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 })));
  const fx = new T.Group(); [0, Math.PI / 2].forEach(a => { const s = new T.Mesh(new T.BoxGeometry(.9, .05, .05), new T.MeshBasicMaterial({ color: C.aqua })); s.rotation.z = a; fx.add(s); });
  filt.add(fx); filt.position.set(3.4, 0, 0); filt.rotation.y = -.35; scene.add(filt);

  const lock = new T.Group();
  const shackle = new T.Mesh(new T.TorusGeometry(.28, .06, 10, 32, Math.PI), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 }));
  shackle.position.y = .28;
  lock.add(shackle, new T.Mesh(new T.BoxGeometry(.75, .55, .25), new T.MeshStandardMaterial({ color: C.aqua, emissive: 0x1f5f55 })));
  lock.position.set(0, 1.7, 0); scene.add(lock);

  const labels = {};
  function label(id, a, b, cls) { const d = document.createElement('div'); d.className = 'qks-lbl ' + (cls || '');
    d.append(a); if (b) { const s = document.createElement('small'); s.textContent = b; d.append(s); } stage.appendChild(d); labels[id] = d; }
  label('a', 'Alice', 'sender'); label('b', 'Bob', 'receiver'); label('e', 'Eve', 'eavesdropper', 'eve');
  label('f', '', 'optical fibre'); label('flt', 'filter +', '');
  const v = new T.Vector3();
  function place(id, x, y, z, on) { const d = labels[id]; d.style.opacity = on ? 1 : 0; if (!on) return;
    v.set(x, y, z).project(cam); d.style.left = ((v.x + 1) / 2 * stage.clientWidth) + 'px'; d.style.top = ((1 - v.y) / 2 * stage.clientHeight) + 'px'; }

  // camera pose per step: [position, look-at]
  const P = [
    [[0, 5.2, 17], [0, 1.2, 0]],      // opening
    [[-1.5, 2.4, 10.5], [-.5, .6, 0]], // message
    [[0, 3, 10.5], [0, .8, 0]],        // key
    [[0, 3.6, 9], [0, 1.2, 0]],        // Eve copies
    [[-6.5, 1.1, 5.2], [0, .1, 0]],    // along the fibre
    [[6.6, 1.3, 5.4], [3.2, 0, 0]],    // close on Bob's filter
    [[0, 2.7, 8.8], [0, .9, 0]],       // Eve measures
    [[0, 3.4, 12.5], [0, .8, 0]],      // QKD
  ];
  const look = new T.Vector3();
  function resize() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
    r.setSize(w, h, false); cam.aspect = w / h;
    // fit both stations across the width; desktop leaves room for the cards on the left
    cam.fov = Math.max(40, 2 * Math.atan((w >= 760 ? 8.4 : 6.6) / (10 * cam.aspect)) * 180 / Math.PI);
    if (w >= 760) cam.setViewOffset(w, h, -w * .12, 0, w, h); else cam.setViewOffset(w, h, 0, h * .17, w, h);
    cam.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(stage); resize();
  const travel = (i, u, start, len) => clamp((u - start - i * .07) / len);
  const rows = s => KEY.forEach((b, i) => { show(keyA[i], s); keyA[i].position.set(-6.05 + i * .3, 1.0, 0);
    show(keyB[i], s); keyB[i].position.set(3.95 + i * .3, 1.0, 0); });

  return { draw(p, clock) {
    const k = Math.min(S - 1, Math.floor(p)), u = p - k, s = k - 1;
    const w = smooth((u - .55) / .45), A = P[k], B = P[Math.min(S - 1, k + 1)];
    cam.position.set(lerp(A[0][0], B[0][0], w) + px * .9, lerp(A[0][1], B[0][1], w) - py * .45, lerp(A[0][2], B[0][2], w));
    look.set(lerp(A[1][0], B[1][0], w), lerp(A[1][1], B[1][1], w), lerp(A[1][2], B[1][2], w)); cam.lookAt(look);
    if (!reduce) { field.rotation.y = clock * .012; field.position.y = Math.sin(clock * .2) * .2; }

    show(eveG, 0); tap.visible = false; show(msg, 0); show(filt, 0); show(lock, 0);
    keyA.concat(keyB, keyT, ghost).forEach(m => show(m, 0)); ph.forEach(q => show(q, 0));
    meter.style.opacity = 0;
    pulse.visible = s >= 3 && !reduce; pulse.position.set(-4 + ((clock * .45) % 1) * 8, 0, 0);

    show(hero, k === 0 ? 2.6 * (1 - ease((u - .5) * 2.2)) + .001 : 0);
    if (k === 0) { hero.rotation.y = reduce ? .4 : clock * .5; hero.userData.bar.rotation.z = reduce ? .8 : clock * .9; }

    if (s === 0) {
      show(msg, 1); msg.position.set(lerp(-5, 5, ease((u - .1) / .6)), .95, 0); msg.rotation.set(0, 0, 0); msg.material.color.setHex(C.white);
    } else if (s === 1) {
      const x = ease((u - .25) / .5), scr = x > 0 && x < 1;
      rows(ease(u / .2)); show(msg, 1); msg.position.set(lerp(-5, 5, x), 1.6, 0);
      msg.rotation.set(scr && !reduce ? clock * 3 : 0, scr && !reduce ? clock * 2 : 0, 0); msg.material.color.setHex(scr ? C.amber : C.white);
    } else if (s === 2) {
      show(eveG, ease(u / .2)); tap.visible = u > .15;
      KEY.forEach((b, i) => { const x = travel(i, u, .12, .5), g = clamp((x - .5) * 3);
        show(keyA[i], 1); keyA[i].position.set(-6.05 + i * .3, 1.0, 0);
        show(keyT[i], x > 0 && x < 1 ? 1 : 0); keyT[i].position.set(lerp(-4, 4, x), 0, 0);
        show(ghost[i], x > .5 ? 1 : 0); ghost[i].position.set(lerp(0, -1.05 + i * .3, g), lerp(0, 2.6, g), 0);
        show(keyB[i], x >= 1 ? 1 : 0); keyB[i].position.set(3.95 + i * .3, 1.0, 0); });
    } else if (s === 3) {
      SEQ.forEach((c, i) => { const x = travel(i, u, .05, .5), q = ph[i];
        show(q, x > 0 && x < 1 ? 1 : 0); tint(q, C.sky); q.position.set(lerp(-4, 4, x), 0, 0); q.userData.bar.rotation.z = POL[c]; });
    } else if (s === 4) {
      show(filt, 1);
      SEQ.forEach((c, i) => { const x = travel(i, u, .02, .5), q = ph[i], f = pick || BOBF[i], plus = f === '+';
        const right = plus === (c === '|' || c === '-');
        const out = right ? c : (plus ? (i % 2 ? '|' : '-') : (i % 2 ? '/' : '\\'));
        show(q, x > 0 && x < 1 ? 1 : 0); q.position.set(lerp(-4, 4.6, x), 0, 0);
        const after = q.position.x > 3.4; q.userData.bar.rotation.z = POL[after ? out : c]; tint(q, after ? (right ? C.aqua : C.amber) : C.sky);
        if (x > 0 && x < 1) { fx.rotation.z = plus ? 0 : Math.PI / 4; labels.flt.firstChild.textContent = 'Bob’s filter ' + (plus ? '+' : '×'); } });
    } else if (s === 5) {
      const nT = Math.round(eveF * 6); show(eveG, eveF > 0 ? 1 : 0); tap.visible = eveF > 0;
      SEQ.forEach((c, i) => { const x = travel(i, u, .02, .45), q = ph[i], tapped = i < nT, hit = tapped && i % 2 === 1 && x > .5;
        show(q, x > 0 && x < 1 ? 1 : 0);
        q.position.set(lerp(-4, 4, x), tapped && x > .44 && x < .56 ? Math.sin((x - .44) / .12 * Math.PI) * .9 : 0, 0);
        q.userData.bar.rotation.z = POL[c] + (hit ? Math.PI / 4 : 0); tint(q, hit ? C.red : C.sky); });
      meter.style.opacity = u > .15 ? 1 : 0;
    } else if (s === 6) {
      const sc = ease(u / .35); show(lock, sc); lock.rotation.y = reduce ? 0 : clock * .6; rows(sc);
    }
    if (!reduce) { eveRing.rotation.x = clock * 1.2; eveBody.rotation.y = clock; }
    place('a', -5, -.95, 0, k > 0); place('b', 5, -.95, 0, k > 0); place('e', 0, 2.75, 0, eveG.visible);
    place('f', -1.8, -.4, 0, s === 3); place('flt', 3.4, -.95, 0, s === 4);
    r.render(scene, cam);
  } };
}
})();
</script>"""


def scrolly_html():
    """Scroll-driven 3-D intro for the Start here chapter (opening + one step per scene)."""
    cards = ['<section class="qks-step hero-step"><div class="qks-card hero">'
             '<h3>Can you send a secret that nobody can steal?</h3>'
             '<p>Physics says yes. Scroll down and watch how, one photon at a time.</p>'
             '<button class="qks-cue">Scroll to begin <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">'
             '<path d="M12 5v13M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
             'stroke-linejoin="round"/></svg></button></div></section>']
    cards += [f'<section class="qks-step"><div class="qks-card"><h3>{s["title"]}</h3><p>{s["text"]}</p>'
              f'{_EXTRA.get(i, "")}</div></section>' for i, s in enumerate(SCENES)]
    return (SCROLLY_CSS + '<div id="qks"><div class="qks-stage"><div class="qks-rail" aria-label="Scenes"></div>'
            '<div class="qks-meter" aria-hidden="true">Errors in the public sample: <b>25 %</b><div class="bar">'
            '<div class="fill"></div><div class="lim"></div></div><div class="note">dashed line = 11 % limit</div></div>'
            '<div class="qks-fallback">The 3-D view needs an internet connection (three.js). The story cards still work.</div>'
            '</div><div class="qks-steps">' + "".join(cards) + '</div></div>' + SCROLLY_JS)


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
