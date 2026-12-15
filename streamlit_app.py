"""Interactive QKD lab: BB84, eavesdropping and QBER, B92, E91, QRNG and a trusted-node network.
Run: streamlit run streamlit_app.py"""
import json
import platform

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import streamlit as st

import netsim
import qkd
import story

st.set_page_config(page_title="QKD Lab", page_icon=":material/key:", layout="wide")

# Ocean Breeze palette (see .streamlit/config.toml)
NAVY, SKY, AQUA, MIST = "#0B3D91", "#3BA7F2", "#7FE7D6", "#E8F6FF"
INK, MUTED, LINE, DANGER, OK = "#0A2540", "#4A6283", "#C5E2F5", "#C2362F", "#0F7B6C"

BASIS = {0: "+", 1: "×"}

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "axes.edgecolor": LINE,
    "axes.labelcolor": INK, "axes.titlecolor": INK, "axes.titleweight": "bold", "axes.titlesize": 11,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": "#E3F0FA",
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "font.size": 9,
})

st.markdown(f"""
<style>
::selection {{ background: {AQUA}; color: {INK}; }}
* {{ scrollbar-color: #9CCBEA transparent; }}
:focus-visible {{ outline: 2px solid {SKY} !important; outline-offset: 2px; }}
.block-container {{ padding-top: 2rem; max-width: 1280px; }}
h3 {{ margin-top: .4rem; letter-spacing: -0.01em; }}

.hero {{ background: {NAVY}; color: #fff; border-radius: 22px; padding: 28px 32px 24px;
        box-shadow: 0 10px 30px -12px rgba(11,61,145,.45); margin-bottom: 1.2rem; }}
.hero h1 {{ color: #fff; font-size: 2.4rem; font-weight: 800; letter-spacing: -0.03em; margin: 0; padding: 0; line-height: 1.1; }}
.hero p.lead {{ color: #CFE8FB; font-size: 1.05rem; margin: .5rem 0 1.1rem; max-width: 62ch; }}
.hero .tag {{ display: inline-block; background: rgba(127,231,214,.16); color: {AQUA}; border: 1px solid rgba(127,231,214,.45);
             border-radius: 999px; padding: 3px 12px; font-size: .78rem; font-weight: 600; }}
.flow {{ display: flex; flex-wrap: wrap; align-items: center; gap: 5px; margin-top: 1.1rem; }}
.flow span.step {{ white-space: nowrap; background: rgba(255,255,255,.10); border: 1px solid rgba(255,255,255,.22); color: #fff;
                  border-radius: 10px; padding: 5px 10px; font-size: .78rem; font-weight: 600; }}
.flow span.step.key {{ background: {AQUA}; color: {INK}; border-color: {AQUA}; }}
.flow span.arrow {{ color: {SKY}; font-weight: 700; }}

.stTabs [role="tablist"] {{ gap: 4px; background: #fff; padding: 6px; border-radius: 14px; width: fit-content; max-width: 100%;
                            border: 1px solid {LINE}; box-shadow: 0 2px 8px -4px rgba(11,61,145,.15); }}
.stTabs [data-testid="stTab"] {{ border-radius: 10px; padding: 8px 16px; transition: background .2s ease-out; }}
.stTabs [data-testid="stTab"]:hover {{ background: {MIST}; }}
.stTabs [data-testid="stTab"][aria-selected="true"] {{ background: {NAVY}; }}
.stTabs [data-testid="stTab"][aria-selected="true"] * {{ color: #fff !important; }}

[data-testid="stMetric"] {{ background: #fff; border: 1px solid {LINE}; border-radius: 14px; padding: 12px 16px;
                           box-shadow: 0 2px 10px -6px rgba(11,61,145,.25); }}
[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-weight: 600; }}
[data-testid="stMetricValue"] {{ color: {NAVY}; font-variant-numeric: tabular-nums; }}
[data-testid="stMain"] [data-testid="stExpander"] details {{ background: #fff; border-radius: 12px; }}
[data-testid="stSidebar"] [data-testid="stExpander"] details {{ background: #12489F; border-color: #2C5BAA; }}
[data-testid="stImage"] img {{ border-radius: 10px; }}

[data-testid="stSidebar"] h2 {{ color: #fff; }}
table.photons {{ width: 100%; border-collapse: separate; border-spacing: 6px; margin: 0 -6px; }}
table.photons th {{ color: #9FC9F2; font-size: .72rem; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; text-align: center; }}
table.photons td {{ background: #12489F; border-radius: 10px; text-align: center; padding: 8px 0;
                    font-family: 'JetBrains Mono', monospace; font-size: 1.25rem; color: {AQUA}; }}
table.photons td.basis {{ color: #fff; font-family: inherit; font-size: 1.1rem; font-weight: 700; background: transparent; }}

[class*="st-key-intro_"] {{ background: #fff; border: 1px solid {LINE}; border-radius: 16px; padding: 16px 20px 6px;
                           box-shadow: 0 4px 16px -10px rgba(11,61,145,.35); margin-bottom: .6rem; }}
[class*="st-key-intro_"] p, [class*="st-key-intro_"] li {{ font-size: 1.02rem; line-height: 1.6; max-width: 78ch; }}
.st-key-start_text p, .st-key-start_text li {{ font-size: 1.04rem; line-height: 1.65; max-width: 74ch; }}
.st-key-start_text h4 {{ color: {NAVY}; margin-top: 1.6rem; letter-spacing: -0.01em; }}
.st-key-start_text table {{ max-width: 74ch; }}
[class*="st-key-nextch_"] button {{ padding: .7rem 1rem; border-radius: 12px; font-weight: 700; }}
.stTabs [role="tabpanel"] {{ animation: chapterIn .32s cubic-bezier(0.16,1,0.3,1); }}
@keyframes chapterIn {{ from {{ opacity: 0; transform: translateY(10px); }} }}
@media (prefers-reduced-motion: reduce) {{ .stTabs [role="tabpanel"] {{ animation-duration: .01s; }} }}
</style>
""", unsafe_allow_html=True)


# Secure network controls: colour-coded groups, a heat-scale noise slider, toggles and scenario pills
st.markdown("""<style>
[class*="st-key-netg_"] { border-radius: 18px; padding: 16px 18px 8px; margin: 4px 0 6px; }
.st-key-netg_who { background: linear-gradient(135deg, #FFFFFF 0%, #E3F1FD 100%); border: 1px solid #C5E2F5; }
.st-key-netg_noise { background: linear-gradient(135deg, #FFFFFF 0%, #FFF3E2 100%); border: 1px solid #F6D9B0; }
.st-key-netg_eve { background: linear-gradient(135deg, #FFFFFF 0%, #FDECEA 100%); border: 1px solid #F5C9C5; }
[class*="st-key-netg_"] [data-testid="stMarkdownContainer"] > p .material-symbols-rounded,
[class*="st-key-netg_"] [data-testid="stMarkdownContainer"] > p span[data-testid="stIconMaterial"] { vertical-align: -4px; }
.st-key-netg_who [data-testid="stIconMaterial"] { color: #0B3D91; }
.st-key-netg_noise [data-testid="stIconMaterial"] { color: #C26A12; }
.st-key-netg_eve [data-testid="stIconMaterial"] { color: #C2362F; }
[class*="st-key-netg_"] input, [class*="st-key-netg_"] textarea { background: #fff !important; }

/* sliders: noise is a heat scale (clean aqua to noisy red); Eve's share is red */
.st-key-netg_noise [data-testid="stSlider"] [role="group"] > div > div:first-child,
.st-key-netg_eve [data-testid="stSlider"] [role="group"] > div > div:first-child { height: 8px; border-radius: 8px; }
.st-key-netg_noise [data-testid="stSlider"] [role="group"] > div > div:first-child {
  background: linear-gradient(90deg, #7FE7D6 0%, #3BA7F2 30%, #F0A040 65%, #E5534B 100%) !important; }
.st-key-netg_eve [data-testid="stSlider"] [role="group"] > div > div:first-child {
  background: linear-gradient(90deg, #F5C9C5, #E5534B) !important; }
[class*="st-key-netg_"] [data-testid="stSlider"] [style*="translate(-50%, -50%)"] {
  width: 22px; height: 22px; border-radius: 50%; background: #fff; border: 3px solid #0B3D91;
  box-shadow: 0 3px 10px -2px rgba(11,61,145,.45); transition: transform .15s ease-out; }
.st-key-netg_noise [data-testid="stSlider"] [style*="translate(-50%, -50%)"] { border-color: #C26A12; }
.st-key-netg_eve [data-testid="stSlider"] [style*="translate(-50%, -50%)"] { border-color: #C2362F; }
[class*="st-key-netg_"] [data-testid="stSlider"] [style*="translate(-50%, -50%)"]:hover { transform: translate(-50%, -50%) scale(1.12) !important; }
[class*="st-key-netg_"] [data-testid="stSliderThumbValue"] p { font-weight: 700; color: #0A2540; }

/* toggles: a larger switch that turns aqua (defence on) or red (unsafe) */
[class*="st-key-netg_"] [data-testid="stCheckbox"] label > span + div {
  width: 50px; height: 28px; border-radius: 999px; background: #C9D7E8; transition: background .25s ease-out; }
[class*="st-key-netg_"] [data-testid="stCheckbox"] label > span + div > div {
  width: 22px; height: 22px; background: #fff; box-shadow: 0 2px 6px rgba(10,37,64,.3); }
.st-key-net_ec [data-testid="stCheckbox"][data-selected="true"] label > span + div { background: linear-gradient(90deg, #3BA7F2, #2BD19A); }
.st-key-net_ig [data-testid="stCheckbox"][data-selected="true"] label > span + div { background: linear-gradient(90deg, #F0A040, #E5534B); }
[class*="st-key-netg_"] [data-testid="stCheckbox"] [data-testid="stWidgetLabel"] p { font-weight: 700; }

/* scenario pills, one colour each; Eve picker turns red on a link */
.st-key-net_preset button[data-variant="pills"] { border-radius: 999px; font-weight: 700; padding: 6px 14px;
  border: 1.5px solid var(--c); color: var(--c); background: color-mix(in srgb, var(--c) 9%, #fff);
  transition: background .2s, color .2s, transform .15s; }
.st-key-net_preset button[data-variant="pills"]:hover { background: var(--c); color: #fff; transform: translateY(-1px); }
.st-key-net_preset button[data-variant="pills"] * { color: inherit !important; }
.st-key-net_preset button:nth-child(1) { --c: #0F7B6C; }
.st-key-net_preset button:nth-child(2) { --c: #C2362F; }
.st-key-net_preset button:nth-child(3) { --c: #C26A12; }
.st-key-net_preset button:nth-child(4) { --c: #5B4FD9; }
.st-key-net_preset button:nth-child(5) { --c: #0B3D91; }
.st-key-net_eve button[data-variant="segmented_control"] { font-weight: 700; }
.st-key-net_eve button[data-variant="segmented_control"][aria-checked="true"] { background: #C2362F; border-color: #C2362F; color: #fff; }
.st-key-net_eve button[data-variant="segmented_control"]:first-child[aria-checked="true"] { background: #0F7B6C; border-color: #0F7B6C; }
.st-key-net_eve button[data-variant="segmented_control"][aria-checked="true"] * { color: #fff !important; }
</style>""", unsafe_allow_html=True)

def bits_str(bits, limit=64):
    s = "".join(map(str, np.asarray(bits)[:limit]))
    return s + ("…" if len(bits) > limit else "")


def verdict(qber, aborted):
    if aborted:
        st.error(f"**QBER {qber:.1%} is above the {qkd.QBER_LIMIT:.0%} limit.** Someone (or something) "
                 "disturbed the photons, so the key is thrown away.", icon=":material/gpp_bad:")
    else:
        st.success(f"**QBER {qber:.1%} is below the {qkd.QBER_LIMIT:.0%} limit.** The key is accepted.",
                   icon=":material/verified_user:")


# ---------------------------------------------------------------- header
_steps = ["Alice prepares", "Channel + Eve?", "Bob measures", "Compare bases", "Sift", "QBER check",
          "Shared key", "Encrypt"]
_flow = '<span class="arrow">→</span>'.join(
    f'<span class="step{" key" if s_ == "Shared key" else ""}">{s_}</span>' for s_ in _steps)
st.markdown(f"""
<div class="hero">
  <h1>QKD Lab</h1>
  <p class="lead">Make a secret key with quantum physics, catch the eavesdropper, and use the key to send a real message.</p>
  <span class="tag">Simulation · NumPy Born-rule model · every run reproducible from its seed</span>
  <div class="flow">{_flow}</div>
</div>
""", unsafe_allow_html=True)

TAB_NAMES = story.TAB_NAMES
GLOSSARY = {TAB_NAMES[0]:
    "- **QKD**: Quantum Key Distribution, sharing a secret key using single photons.\n"
    "- **Key**: a random list of 0s and 1s known only to sender and receiver.\n"
    "- **Encrypt**: scramble a message so only the key holder can read it.\n"
    "- **XOR**: compare two bits; same gives 0, different gives 1. Message XOR key = scrambled message.\n"
    "- **Photon**: the smallest packet of light. **Polarisation**: the direction it wiggles (| — / \\).\n"
    "- **Filter (basis)**: + reads | and —; × reads / and \\. Wrong filter = coin toss and a changed photon.\n"
    "- **Alice / Bob / Eve**: sender / receiver / eavesdropper.\n"
    "- **QBER**: Quantum Bit Error Rate, the share of compared bits that disagree. Above 11 % = key dropped."}
GLOSSARY.update(zip([TAB_NAMES[i] for i in (1, 2, 3, 5, 4, 6)], [
    "- **Photon / polarisation**: a single particle of light; its angle (| — / \\) carries the bit.\n"
    "- **Basis (filter)**: the pair of directions used to send or read: + (| —) or × (/ \\).\n"
    "- **Sifting**: Alice and Bob announce only their bases and keep the positions where they matched (about half).\n"
    "- **QBER**: quantum bit error rate = wrong bits ÷ compared bits, measured on a public sample.\n"
    "- **Abort limit (11 %)**: above this QBER no secure key is possible, so the key is thrown away.\n"
    "- **Intercept-resend**: Eve measures each photon with a random filter and sends a new one: 25 % QBER.\n"
    "- **No-cloning**: an unknown quantum state cannot be copied, so Eve must measure and disturb it.",
    "- **Channel noise (bit flip)**: chance p that a photon's bit flips by accident; noise alone gives QBER ≈ p.\n"
    "- **Repeated runs / error bars**: each point is the mean of many independent runs, ± one standard deviation.\n"
    "- **Baseline (calibration)**: the wire's normal QBER, measured first with no attacker (100 000 photons).\n"
    "- **Binomial test**: how likely this many errors are if only the usual noise is present.\n"
    "- **p-value**: that likelihood. Below 1 % means the extra errors are blamed on a spy.\n"
    "- **False alarm**: a spy reported when there was none (about 0–1 % here).\n"
    "- **Detection power**: how often a spy tapping a given fraction is caught.",
    "- **B92**: uses only two photon states, | for 0 and / for 1.\n"
    "- **Non-orthogonal states**: states that cannot be told apart perfectly in one measurement.\n"
    "- **Conclusive click**: a result impossible for one of the two states, so Bob knows the bit (about 25 %).\n"
    "- **E91**: key from entangled photon pairs, one photon to Alice and one to Bob.\n"
    "- **Entanglement**: two photons sharing one state; measured at the same angle they always agree.\n"
    "- **Bell / CHSH test**: a number S from four angle pairs. Classical ≤ 2, quantum up to 2.83 (2√2).\n"
    "- **S ≤ 2**: the pairs are no longer entangled, so someone measured them.",
    "- **QRNG**: quantum random number generator: measure / with the + filter for a true 50/50 bit.\n"
    "- **Bias (source tilt)**: a misaligned source that makes one bit more likely.\n"
    "- **Monobit test**: are there about as many 1s as 0s?\n"
    "- **Runs test**: are streaks like 000 or 1111 as common as chance predicts?\n"
    "- **Chi-square (4-bit blocks)**: do all 16 patterns 0000–1111 appear equally often?\n"
    "- **Serial correlation**: does one bit predict the next? Should be near 0.\n"
    "- **Pass rule**: a test passes when its p-value ≥ 0.01.",
    "- **Link**: one BB84 run between two neighbouring stations.\n"
    "- **Trusted node (relay)**: a station that sees both its keys in the clear; it must be physically secure.\n"
    "- **XOR key forwarding**: a relay announces left key XOR right key; only the receiver can use it.\n"
    "- **One-time pad**: message XOR key. Unbreakable if the key is random, secret, as long as the message and used once.\n"
    "- **Ciphertext**: the encrypted bits, the only thing sent in public.\n"
    "- **Error correction**: comparing parities of blocks to find and fix the bits noise flipped.\n"
    "- **Parity bits leaked**: what error correction reveals in public; removed later.\n"
    "- **Privacy amplification**: shrinks the key with a random hash so Eve's partial knowledge is erased.",
    "- **Simulation**: software model, no optical hardware.\n"
    "- **Born rule**: P(bit 0) = cos²(photon angle − filter angle).\n"
    "- **Seed**: starting number of the random generator; the same seed repeats the same run.\n"
    "- **Run record**: JSON log of every setting and result, for evidence and replay.\n"
    "- **Not simulated**: photon loss, detector effects, channel authentication, finite-key proofs.",
]))


NET_DEFAULTS = dict(net_s="Alice", net_r="Bob", net_rel="Relay 1", net_msg="Meet at gate 3 at 09:00.",
                    net_eve="Nobody", net_ef=1.0, net_ec=True, net_ig=False)
for _k, _v in NET_DEFAULTS.items():
    st.session_state.setdefault(_k, _v)
# quick scenario -> (noise on first link, noise on the others, Eve on first link?, error correction, ignore alarm)
NET_PRESETS = {
    "Normal day": (0.02, 0.02, False, True, False),
    "Spy on a link": (0.02, 0.02, True, True, False),
    "Noisy fibre": (0.05, 0.01, False, True, False),
    "No error correction": (0.04, 0.01, False, False, False),
    "Ignore the alarm": (0.02, 0.02, True, True, True),
}


def apply_preset():
    name = st.session_state.get("net_preset")
    if not name:
        return
    first, rest, spy, ec, ig = NET_PRESETS[name]
    ss = st.session_state
    hops = [ss.net_s.strip() or "Sender"] + [x.strip() for x in ss.net_rel.split(",") if x.strip()] + \
           [ss.net_r.strip() or "Receiver"]
    for i in range(len(hops) - 1):
        ss[f"ln{i}"] = first if i == 0 else rest
    ss.update(net_eve=f"{hops[0]} → {hops[1]}" if spy else "Nobody", net_ef=1.0, net_ec=ec, net_ig=ig, net_preset=None)


def goto(i):
    st.session_state["tab"] = TAB_NAMES[i]


def intro(i):
    head, body = story.INTROS[i]
    with st.container(key=f"intro_{i}"):
        st.markdown(f"**In plain words.** {head}")
        st.markdown(body)


def next_chapter(i):
    """Footer of chapter i: what comes next and a button that moves there (story.TRANSITION_JS animates it)."""
    st.divider()
    j = (i + 1) % len(TAB_NAMES)
    title, teaser = story.CHAPTERS[j][1:]
    c1, c2 = st.columns([3, 1], vertical_alignment="center")
    if j:
        c1.markdown(f"**Next: {title}.** {teaser}")
        label = f"Next: {title}"
    else:
        c1.markdown("**That is the whole lab.** Go back to the start, or open any chapter from the tabs above.")
        label = "Back to the start"
    c2.button(label, key=f"nextch_{j}", type="primary", icon=":material/arrow_forward:", icon_position="right",
              on_click=goto, args=(j,), width="stretch")

with st.sidebar:
    st.header("Run settings")
    seed = st.number_input("Random seed", 0, 10_000, 7, help="Same seed = same result, so runs can be repeated.")
    st.divider()
    st.markdown("**The 4 photons**")
    st.markdown(
        '<table class="photons"><tr><th>basis</th><th>bit 0</th><th>bit 1</th></tr>'
        '<tr><td class="basis">+</td><td>|</td><td>—</td></tr>'
        '<tr><td class="basis">×</td><td>/</td><td>\\</td></tr></table>', unsafe_allow_html=True)
    st.markdown("Right filter → exact bit. Wrong filter → 50/50 coin toss **and the photon changes**.")
    st.divider()
    # the glossary follows the open tab (st.tabs with a key reports it in session_state)
    open_name = st.session_state.get("tab")
    open_name = open_name if open_name in GLOSSARY else TAB_NAMES[0]
    with st.expander(f"Glossary: {open_name.split(': ', 1)[1]}", icon=":material/menu_book:"):
        st.markdown(GLOSSARY[open_name])

tabs = st.tabs(TAB_NAMES, key="tab", on_change="rerun")
st.html(story.transition_js(), unsafe_allow_javascript=True)

# ---------------------------------------------------------------- 0. start here
with tabs[0]:
    st.subheader("Start here: what is this lab about?")
    st.markdown("No physics needed. **Scroll** through the story below: the 3-D scene moves with you, and two "
                "scenes let you try things yourself. Then read the short sections underneath.")
    st.html(story.scrolly_html(), unsafe_allow_javascript=True)
    with st.container(key="start_text"):
        for head, body in story.START_MD:
            st.markdown(f"#### {head}")
            st.markdown(body)
    next_chapter(0)

# ---------------------------------------------------------------- 1. BB84
with tabs[1]:
    intro(1)
    st.subheader("BB84 step by step")
    c1, c2, c3, c4 = st.columns(4)
    n = c1.slider("Photons sent", 8, 64, 16, 4)
    eve = c2.slider("Eve taps this fraction", 0.0, 1.0, 0.0, 0.25,
                    help="Intercept-resend: Eve measures with a random filter and sends a new photon.")
    noise = c3.slider("Channel noise (flip chance)", 0.0, 0.25, 0.0, 0.01)
    sample = c4.slider("Share of sifted bits checked", 0.25, 0.75, 0.5, 0.05)
    r = qkd.bb84(n, eve=eve, noise=noise, sample=sample, seed=int(seed))

    role = np.full(n, "dropped (bases differ)", dtype=object)
    role[r["check"]] = "checked in public"
    role[r["keep"]] = "key"
    df = pd.DataFrame({
        "#": np.arange(1, n + 1),
        "Alice bit": r["a_bits"],
        "Alice basis": [BASIS[b] for b in r["a_bases"]],
        "Photon sent": qkd.photon_symbol(r["sent"]),
        "Eve filter": [BASIS[b] if t else "" for b, t in zip(r["e_bases"], r["tapped"])],
        "Photon after Eve": [s if t else "" for s, t in zip(qkd.photon_symbol(r["after_eve"]), r["tapped"])],
        "Noise flip": ["flipped" if f else "" for f in r["flipped"]],
        "Bob basis": [BASIS[b] for b in r["b_bases"]],
        "Bob bit": r["b_bits"],
        "Bases match": ["yes" if m else "no" for m in r["match"]],
        "Use": role,
        "Error": ["error" if (m and e) else "" for m, e in zip(r["match"], r["err"])],
    })

    def shade(row):
        if row["Use"].startswith("dropped"):
            return ["color: #999"] * len(row)
        if row["Error"]:
            return [f"background-color: #FDE8E7; color: {DANGER}"] * len(row)
        return [""] * len(row)

    st.dataframe(df.style.apply(shade, axis=1), hide_index=True, width="stretch",
                 height=min(38 * n + 40, 640))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Photons sent", n)
    m2.metric("Sifted (bases matched)", r["sifted"], f"{r['sifted'] / n:.0%} of sent", delta_arrow="off")
    m3.metric("Checked in public", r["check"].size)
    m4.metric("QBER (estimated)", f"{r['qber']:.1%}" if r["check"].size else "–")
    if r["check"].size:
        verdict(r["qber"], r["aborted"])
    if r["check"].size < 30:
        st.caption(f"Only {r['check'].size} bits were checked. With so few, Eve can slip through by luck "
                   f"(chance (3/4)^{r['check'].size} = {0.75 ** r['check'].size:.1%} if she taps everything). "
                   "Real links check thousands of bits; see the QBER study tab.")
    st.markdown(f"**Alice's key:** `{bits_str(r['key_alice'])}`  \n**Bob's key:** `{bits_str(r['key_bob'])}`")
    if eve > 0:
        st.info(f"Eve learned {r['eve_info']:.0%} of the key bits (she guessed the right filter there). "
                "That is why a key with errors is never used.")
    with st.expander("Why does this work?"):
        st.markdown(
            "1. Alice picks a random **bit** and a random **basis** for every photon.\n"
            "2. Bob picks his own random basis. Same basis → he reads Alice's bit; other basis → random.\n"
            "3. They announce **only the bases**, never the bits, and keep the matches (≈ 50%). This is **sifting**.\n"
            "4. They reveal a sample of the kept bits. Errors mean a disturbance.\n"
            "5. **Eve** must guess a filter too. Wrong half of the time → she changes the photon → "
            "Bob gets a wrong bit half of those times → **½ × ½ = 25 % QBER**.\n"
            "6. She cannot copy a photon first (**no-cloning**), so she cannot avoid the errors."
        )

    next_chapter(1)

# ---------------------------------------------------------------- 2. QBER study
with tabs[2]:
    intro(2)
    st.subheader("Who caused the errors: noise or a spy?")
    st.markdown(
        "A single QBER number cannot say *why* bits are wrong: noise and Eve both make random errors. "
        "So the link is first **calibrated** (its normal QBER measured with no attacker), and every new run is "
        "compared with that baseline using a **binomial test**: *how likely are this many errors if only the "
        "usual noise were present?* If that chance is below 1 %, the extra errors are blamed on an eavesdropper."
    )
    d1, d2, d3 = st.columns(3)
    dn = d1.slider("Link's usual noise (wire quality)", 0.0, 0.10, 0.03, 0.01)
    df_ = d2.slider("Eve taps this fraction today", 0.0, 1.0, 0.2, 0.05)
    dph = d3.select_slider("Photons this run", [1000, 2000, 4000, 8000], 4000, key="dph")

    @st.cache_data
    def baseline_for(noise, seed):
        return qkd.calibrate(noise, seed=seed + 999)

    base = baseline_for(dn, int(seed))
    diag = qkd.diagnose(qkd.bb84(dph, eve=df_, noise=dn, seed=int(seed) + 5), base)
    g1, g2, g3, g4 = st.columns(4)
    g1.metric("Calibrated baseline QBER", f"{diag['baseline']:.2%}")
    g2.metric("Today's QBER", f"{diag['qber']:.2%}", f"{diag['qber'] - diag['baseline']:+.2%} vs baseline",
              delta_color="inverse")
    g3.metric("p-value (noise alone)", f"{diag['p_value']:.2g}")
    g4.metric("Estimated Eve tapping", f"{diag['eve_estimate']:.0%}" if diag["suspect"] else "–")
    if diag["suspect"]:
        st.error(f"**Suspected eavesdropper.** {diag['errors']} errors in {diag['checked']} checked bits is far more "
                 f"than this wire's usual {diag['baseline']:.1%} can explain. About {diag['eve_estimate']:.0%} of the "
                 "photons look intercepted. Link blocked.", icon=":material/visibility:")
    elif diag["qber"] > qkd.QBER_LIMIT:
        st.warning("**Channel too noisy.** The errors match this wire's usual noise (no sign of a spy), "
                   "but there are too many to make a secure key. Fix or replace the link.", icon=":material/build:")
    else:
        st.success("**Normal channel noise.** The errors are what this wire usually produces.", icon=":material/verified_user:")


    with st.expander("Optional: graphs from many repeated runs", icon=":material/monitoring:"):
        st.markdown("##### QBER vs channel noise and vs eavesdropping")
        c1, c2, c3 = st.columns(3)
        sn = c1.select_slider("Photons per run", [1000, 2000, 4000, 8000], 4000)
        reps = c2.select_slider("Repeated runs per point", [5, 10, 20, 40], 20)
        pmax = c3.select_slider("Max noise", [0.1, 0.15, 0.2, 0.3], 0.2)

        @st.cache_data
        def sweep(n, repeats, pmax, seed):
            noises = np.round(np.linspace(0, pmax, 11), 3)
            rows = qkd.qber_sweep("BB84", noises, 0.0, n, repeats, seed) + \
                qkd.qber_sweep("BB84", noises, 1.0, n, repeats, seed + 1)
            eves = np.round(np.linspace(0, 1, 11), 2)
            erows = []
            for f in eves:
                q = [qkd.bb84(n, eve=f, seed=seed + 7 * k + int(f * 100))["qber_true"] for k in range(repeats)]
                erows.append(dict(eve_fraction=float(f), qber_mean=float(np.mean(q)), qber_std=float(np.std(q))))
            return pd.DataFrame(rows), pd.DataFrame(erows)

        noise_df, eve_df = sweep(sn, reps, pmax, int(seed))
        fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
        for e, lab, col in [(0.0, "noise only", SKY), (1.0, "noise + Eve (all photons)", DANGER)]:
            d = noise_df[noise_df.eve == e]
            ax[0].errorbar(d.noise, d.qber_mean, yerr=d.qber_std, marker="o", capsize=3, label=lab, color=col)
        ax[0].plot([0, pmax], [0, pmax], ":", color=MUTED, label="QBER = p")
        ax[0].axhline(qkd.QBER_LIMIT, ls="--", color=NAVY, lw=1.2, label="11 % abort limit")
        ax[0].set(xlabel="channel flip probability p", ylabel="QBER", title="QBER vs channel noise")
        ax[0].legend(fontsize=8)
        ax[1].errorbar(eve_df.eve_fraction, eve_df.qber_mean, yerr=eve_df.qber_std, marker="o", capsize=3,
                       color=DANGER, label="measured")
        ax[1].plot([0, 1], [0, 0.25], ":", color=MUTED, label="theory: fraction / 4")
        ax[1].axhline(qkd.QBER_LIMIT, ls="--", color=NAVY, lw=1.2)
        ax[1].set(xlabel="fraction of photons Eve taps", ylabel="QBER", title="QBER vs eavesdropping (no noise)")
        ax[1].legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
        st.caption(f"Each point = mean ± std over {reps} independent runs of {sn} photons (seed {seed}).")
        st.markdown(
            "**How to read it**\n"
            "- **Noise only:** QBER ≈ p. A clean fibre stays well under 11 %.\n"
            "- **Eve on every photon:** QBER jumps by about **25 %**, whatever the noise.\n"
            "- **Eve on a fraction f:** QBER ≈ f / 4. Above ≈ 44 % tapping she always crosses the limit.\n"
            "- **Separating the two:** measure the channel's own QBER first (no Eve) as a baseline. "
            "Anything above that baseline is treated as an attack, because QBER alone cannot tell "
            "*who* caused an error. If the total passes 11 %, the key is dropped either way."
        )
        cc1, cc2 = st.columns(2)
        cc1.download_button("Download noise study (CSV)", noise_df.to_csv(index=False), "qber_vs_noise.csv")
        cc2.download_button("Download Eve study (CSV)", eve_df.to_csv(index=False), "qber_vs_eve.csv")

        st.divider()
        st.markdown("##### How often is a spy caught?")
        @st.cache_data
        def detection_curve(noise, n, seed, repeats=40):
            b = qkd.calibrate(noise, seed=seed + 999)
            rows = []
            for f in np.round(np.linspace(0, 0.5, 11), 2):
                ds = [qkd.diagnose(qkd.bb84(n, eve=f, noise=noise, seed=seed + 13 * k + int(f * 100)), b)
                      for k in range(repeats)]
                rows.append(dict(eve_fraction=f, flagged_as_spy=np.mean([d["suspect"] for d in ds]),
                                 qber_over_11=np.mean([d["qber"] > qkd.QBER_LIMIT for d in ds])))
            return pd.DataFrame(rows)

        det = detection_curve(dn, dph, int(seed))
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.plot(det.eve_fraction, det.flagged_as_spy, "o-", color=DANGER, label="flagged by baseline test")
        ax.plot(det.eve_fraction, det.qber_over_11, "s--", color=MUTED, label="caught by 11 % rule alone")
        ax.set(xlabel="fraction of photons Eve taps", ylabel="share of 40 runs", ylim=(-0.05, 1.05),
               title=f"Detection power on a wire with {dn:.0%} usual noise ({dph} photons)")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
        st.caption(f"False-alarm rate with no Eve: {det.flagged_as_spy.iloc[0]:.0%} (expected ≈ 1 %). "
                   "**Limit:** a fault that suddenly makes the fibre noisier than its calibration also exceeds the "
                   "baseline and is flagged the same way; QBER alone cannot tell a new fault from a spy, so the "
                   "safe response is the same: stop and inspect the link.")
    next_chapter(2)

# ---------------------------------------------------------------- 3. B92 & E91
with tabs[3]:
    intro(3)
    st.subheader("Two more protocols")
    c1, c2, c3 = st.columns(3)
    pn = c1.select_slider("Photons / pairs", [200, 1000, 5000, 20000], 5000)
    peve = c2.slider("Eve taps this fraction ", 0.0, 1.0, 0.0, 0.25)
    pnoise = c3.slider("Channel noise ", 0.0, 0.2, 0.0, 0.01)
    left, right = st.columns(2)
    with left:
        st.markdown("#### B92: only two photon types")
        st.markdown("Bit 0 → `|`, bit 1 → `/`. Bob keeps a bit **only when his result is impossible "
                    "for one of the two photons** (a *conclusive* click), about 25 % of the time.")
        b = qkd.b92(pn, eve=peve, noise=pnoise, seed=int(seed))
        k1, k2 = st.columns(2)
        k1.metric("Kept bits", b["sifted"], f"{b['sifted'] / pn:.0%} of sent", delta_arrow="off")
        k2.metric("QBER", f"{b['qber']:.1%}")
        verdict(b["qber"], b["aborted"])
        st.code(f"Alice key {bits_str(b['key_alice'], 48)}\nBob key   {bits_str(b['key_bob'], 48)}")
    with right:
        st.markdown("#### E91: entangled twin photons")
        st.markdown("A source sends one photon of each entangled pair to Alice and one to Bob. "
                    "Same angle → identical bits (the key). Other angles → a **Bell (CHSH) test**.")
        e = qkd.e91(pn, eve=peve, noise=pnoise, seed=int(seed))
        k1, k2, k3 = st.columns(3)
        k1.metric("Key bits", e["sifted"], f"{e['sifted'] / pn:.0%} of pairs", delta_arrow="off")
        k2.metric("Key QBER", f"{e['qber']:.1%}")
        k3.metric("CHSH S", f"{e['S']:.2f}", "quantum" if not e["aborted"] else "≤ 2: classical", delta_arrow="off",
                  delta_color="normal" if not e["aborted"] else "inverse")
        if e["aborted"]:
            st.error("**S ≤ 2:** the pairs are no longer entangled. Someone measured them, so the key is discarded.", icon=":material/gpp_bad:")
        else:
            st.success("**S > 2:** the pairs are still entangled, so nobody looked. The key is accepted.", icon=":material/verified_user:")
        fig, ax = plt.subplots(figsize=(5.5, 1.3))
        ax.barh([0], [e["S"]], color=NAVY if not e["aborted"] else DANGER, height=0.5)
        ax.axvline(2, color=INK, ls="--", lw=1)
        ax.axvline(2 * np.sqrt(2), color=SKY, ls=":", lw=1.5)
        ax.text(2.02, 0.3, "classical limit 2", fontsize=8)
        ax.text(2.6, -0.45, "quantum max 2.83", fontsize=8, color=MUTED)
        ax.set(xlim=(0, 3), yticks=[])
        st.pyplot(fig)

    @st.cache_data
    def compare(n, seed):
        rows = []
        for name, fn in [("BB84", qkd.bb84), ("B92", qkd.b92), ("E91", qkd.e91)]:
            ok, bad = fn(n, seed=seed), fn(n, eve=1.0, seed=seed + 1)
            rows.append({
                "Protocol": name,
                "Quantum resource": {"BB84": "4 single-photon states", "B92": "2 non-orthogonal states",
                                     "E91": "entangled pairs"}[name],
                "Bits kept / sent": f"{ok['sifted'] / n:.0%}",
                "QBER, no Eve": f"{ok.get('qber_true', ok['qber']):.1%}",
                "QBER, Eve on all": f"{bad.get('qber_true', bad['qber']):.1%}",
                "How Eve is caught": "CHSH S drops " + f"{ok['S']:.2f} → {bad['S']:.2f}" if name == "E91" else "QBER rises",
            })
        return pd.DataFrame(rows)

    st.markdown("#### Comparison (20 000 photons each)")
    st.dataframe(compare(20000, int(seed)), hide_index=True, width="stretch")

    next_chapter(3)

# ---------------------------------------------------------------- 4. QRNG
with tabs[5]:
    intro(5)
    st.subheader("Quantum random number generator")
    st.markdown("Prepare `/` and measure with the + filter: the answer is a perfect 50/50 coin toss. "
                "Tilt the source to see the statistical checks catch a biased generator.")
    c1, c2 = st.columns(2)
    qn = c1.select_slider("Bits", [1024, 4096, 16384, 65536], 16384)
    tilt = c2.slider("Source tilt (deg), 0 = fair", 0.0, 15.0, 0.0, 0.5)
    bits = qkd.qrng(qn, tilt=tilt, seed=int(seed))
    tests = pd.DataFrame(qkd.randomness_tests(bits))
    tests["result"] = np.where(tests.passed, "pass", "fail")
    l, rr = st.columns([1, 2])
    side = 64
    grid = bits[: side * side].reshape(-1, side)
    pal = np.array([[11, 61, 145], [127, 231, 214]], dtype=np.uint8)  # 0 = navy, 1 = aqua
    l.image(pal[grid], width=256,
            caption="first 4096 bits (aqua = 1, navy = 0)")
    rr.dataframe(tests[["test", "statistic", "p_value", "result"]].style.map(
        lambda v: f"color: {OK}; font-weight: 600" if v == "pass" else f"color: {DANGER}; font-weight: 600",
        subset=["result"]), hide_index=True, width="stretch",
                 column_config={"p_value": st.column_config.NumberColumn(format="%.4f")})
    rr.caption("Pass if p ≥ 0.01. These are basic checks, not a full NIST SP 800-22 certification. "
               "In this simulation the randomness comes from NumPy's generator; on real hardware it "
               "would come from the photon measurement itself.")
    rr.download_button("Download bits (.txt)", "".join(map(str, bits)), "qrng_bits.txt")

    next_chapter(5)

# ---------------------------------------------------------------- 5. network
with tabs[4]:
    intro(4)
    st.subheader("Secure communication over a trusted-node network")
    st.markdown("Type in **any scenario**, or start from a quick one: who sends, who receives, which relays sit "
                "in between, how noisy each fibre is and where a spy might listen. The 3-D story below replays it.")
    st.pills("Quick scenarios", list(NET_PRESETS), key="net_preset", on_change=apply_preset,
             help="Fills in the settings below for a ready-made case. You can change anything afterwards.")
    with st.container(key="netg_who"):
        st.markdown(":material/group: **Who talks, and what is the secret?**")
        c1, c2, c3 = st.columns(3)
        sender = c1.text_input("Sender", key="net_s")
        receiver = c2.text_input("Receiver", key="net_r")
        relays_txt = c3.text_input("Relays in between", key="net_rel",
                                   help="Comma separated, e.g. Relay A, Relay B. Leave empty for a direct link.")
        message = st.text_area("Secret message", key="net_msg", max_chars=500)
    relays = [s.strip() for s in relays_txt.split(",") if s.strip()]
    nodes = [sender.strip() or "Sender"] + relays + [receiver.strip() or "Receiver"]
    link_names = [f"{nodes[i]} → {nodes[i + 1]}" for i in range(len(nodes) - 1)]

    with st.container(key="netg_noise"):
        st.markdown(":material/waves: **How noisy is each fibre?** Each link is calibrated at this level with no spy.")
        ncols = st.columns(len(link_names))
        for i in range(len(link_names)):
            st.session_state.setdefault(f"ln{i}", 0.0)
        link_noise = [ncols[i].slider(link_names[i], 0.0, 0.15, step=0.01, key=f"ln{i}")
                      for i in range(len(link_names))]
    with st.container(key="netg_eve"):
        st.markdown(":material/visibility: **The spy, and your defences**")
        if st.session_state.get("net_eve") not in ["Nobody"] + link_names:
            st.session_state["net_eve"] = "Nobody"
        eve_pick = st.segmented_control("Where is Eve listening?", ["Nobody"] + link_names, key="net_eve")
        eve_choice = eve_pick if eve_pick and eve_pick != "Nobody" else "none"
        c1, c2, c3 = st.columns([2, 1.3, 1.3], vertical_alignment="center")
        eve_frac = c1.slider("Eve taps this share of photons", 0.0, 1.0, step=0.25, key="net_ef",
                             disabled=eve_choice == "none")
        correct = c2.toggle("Error correction", key="net_ec",
                            help="Fix the bits noise flipped, then shrink the key so Eve's partial knowledge is useless.")
        ignore = c3.toggle("Ignore the alarm (unsafe)", key="net_ig",
                           help="Deliver the message even when a link fails, to see what happens.")
    eve_link = None if eve_choice == "none" else link_names.index(eve_choice)

    @st.cache_data
    def link_baseline(noise, seed):
        return qkd.calibrate(noise, seed=seed + 999)

    baselines = [link_baseline(p, int(seed) + 31 * i) for i, p in enumerate(link_noise)]
    net = qkd.relay_network(nodes, message or " ", link_noise, eve_link, eve_frac, seed=int(seed),
                            ignore_alarm=ignore, correct=correct, baselines=baselines)

    def link_status(l):
        if l["diag"]["suspect"]:
            return f"Spy suspected (~{l['diag']['eve_estimate']:.0%} tapped): blocked"
        if l["run"]["aborted"]:
            return "Too noisy: QBER > 11 %, matches usual noise"
        if l["post"] is not None and not l["post"]["ok"]:
            return "Too noisy to distil a secure key"
        return "Key OK"

    st.markdown("**Watch the run in 3-D.** Scroll through it: every number comes from this exact run, so "
                "changing any setting above rebuilds the story.")
    st.html(netsim.network3d_html(net, [link_status(l) for l in net["links"]], message or " ", eve_link,
                                  correct, ignore), unsafe_allow_javascript=True)

    st.dataframe(pd.DataFrame([{
        "Link": f"{l['frm']} → {l['to']}", "Status": link_status(l), "Photons": l["run"]["n"], "Sifted": l["run"]["sifted"],
        "Checked": l["run"]["check"].size, "Usual QBER (calibrated)": f"{l['diag']['baseline']:.1%}",
        "QBER": f"{l['run']['qber']:.1%}", "p (noise alone)": f"{l['diag']['p_value']:.2g}",
        "Raw key": l["run"]["key_alice"].size,
        "Errors fixed": l["post"]["fixed"] if l["post"] else None,
        "Parity bits leaked": l["post"]["leaked"] if l["post"] else None,
        "Final secret key": l["post"]["final"] if l["post"] else None,
    } for l in net["links"]]).style.map(
        lambda v: f"color: {OK}; font-weight: 600" if v == "Key OK" else f"color: {DANGER}; font-weight: 600",
        subset=["Status"]).format(precision=0, na_rep="–"), hide_index=True, width="stretch",
        column_config={"Status": st.column_config.TextColumn(width="large")})
    with st.expander("What do error correction and privacy amplification do?"):
        st.markdown(
            "**Error correction (Cascade-style).** Noise flips a few bits, so Alice's and Bob's keys differ slightly. "
            "Both shuffle their keys the same way, cut them into blocks and compare each block's **parity** "
            "(odd/even number of 1s) in public. A block with different parity holds an error; halving it again and "
            "again finds the wrong bit, and Bob flips it. Repeated with new shuffles until nothing is found; a final "
            "random-parity check confirms both keys are identical.\n\n"
            "**Privacy amplification.** Every parity said aloud leaks one bit to Eve, and Eve may know a little "
            "from tapping. So both multiply the key by the same public random 0/1 matrix, giving a **shorter** key: "
            "final length = raw × (1 − h(QBER)) − leaked bits − 16. Eve's partial knowledge does not survive the mixing.\n\n"
            "This simple method works up to about 6 % QBER; real systems (full Cascade, LDPC codes) reach 11 %."
        )

    if relays:
        st.markdown(
            "**Key forwarding.** Each relay holds two keys (one per link). It announces "
            "*left key XOR right key* in public. This reveals nothing on its own, but the receiver "
            "XORs it into its own key and ends up with the sender's key. "
            "**Trusted-node assumption:** every relay sees the keys in the clear, so every relay "
            "must be trusted and physically secure."
        )
    L = net["msg_bits"].size
    st.markdown("**Encryption (one-time pad: message XOR key)**")
    st.code(
        f"message bits  {bits_str(net['msg_bits'])}\n"
        f"sender key    {bits_str(net['send_key'])}\n"
        f"ciphertext    {bits_str(net['cipher'])}\n"
        f"receiver key  {bits_str(net['recv_key'])}\n"
        f"key bits that differ: {net['key_errors']} of {L}"
    )
    st.caption("Ciphertext (hex): " + np.packbits(net["cipher"].astype(np.uint8)).tobytes().hex())
    if not net["ok"] and not ignore:
        why = "; ".join(f"{l['frm']} → {l['to']}: {link_status(l)}" for l in net["links"] if l["failed"])
        st.error(f"Message **not sent**. {why}.", icon=":material/block:")
    elif not net["ok"]:
        st.warning("The alarm was ignored. The receiver decrypts with a damaged key:")
        st.code(net["received"])
    elif net["received"] == message:
        st.success(f"{nodes[-1]} decrypted: “{net['received']}”", icon=":material/mark_email_read:")
    else:
        st.warning("All links passed, but noise left a few key bits different, so parts of the message are "
                   "garbled. Turn on **error correction + privacy amplification** to fix this.")
        st.code(net["received"])

    next_chapter(4)

# ---------------------------------------------------------------- 6. record
with tabs[6]:
    intro(6)
    st.subheader("What is simulated, and how")
    st.markdown(f"""
- **Type of output:** software simulation. No optical hardware; no claim of real-world security.
- **Simulator:** custom NumPy model in `qkd.py` (Python {platform.python_version()}, NumPy {np.__version__},
  SciPy {scipy.__version__}). The E91 correlation formula is cross-checked against a PennyLane Bell-state
  circuit in `test_qkd.py`.
- **Photons:** ideal single photons as polarisation angles. Measurement uses the Born rule
  P(bit 0) = cos²(photon angle − filter angle).
- **Channel noise:** bit-flip channel with probability p (no loss, no dark counts, no multi-photon pulses).
- **Eve:** intercept-resend with a random +/× filter on a chosen fraction of photons
  (E91: she measures the pair at 0° or 45°). Other attacks (photon-number splitting, collective) are not modelled.
- **Abort rule:** QBER above {qkd.QBER_LIMIT:.0%} (BB84, B92, relay links); CHSH S ≤ 2 (E91).
- **Post-processing (network tab):** Cascade-style BINARY error correction with shuffled passes and a
  32-bit random-parity verification; privacy amplification by a public random binary matrix
  (universal hashing), final length = raw·(1 − h(QBER)) − leaked − 16 (asymptotic bound, no finite-key analysis).
- **Not simulated:** authentication of the public channel, finite-key security proofs.
- **Key use:** one-time pad (XOR). The key is as long as the message and used once.
- **Randomness:** NumPy PCG64 pseudo-random generator stands in for quantum randomness.
""")
    record = dict(seed=int(seed), bb84=dict(photons=n, eve=eve, noise=noise, check_share=sample,
                                            sifted=int(r["sifted"]), qber=r["qber"], aborted=r["aborted"]),
                  network=dict(nodes=nodes, link_noise=link_noise, eve_link=eve_choice, eve_fraction=eve_frac,
                               link_qber=[l["run"]["qber"] for l in net["links"]], delivered=net["delivered"]))
    st.markdown("**Current run record**")
    st.json(record)
    st.download_button("Download run record (JSON)", json.dumps(record, indent=2), "run_record.json")
    next_chapter(6)
