"""Interactive QKD lab: BB84, eavesdropping and QBER, B92, E91, QRNG and a trusted-node network.
Run: streamlit run streamlit_app.py"""
import json
import platform

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import streamlit as st

import qkd

st.set_page_config(page_title="QKD Lab", page_icon="🔐", layout="wide")

BASIS = {0: "➕", 1: "✖️"}


def bits_str(bits, limit=64):
    s = "".join(map(str, np.asarray(bits)[:limit]))
    return s + ("…" if len(bits) > limit else "")


def verdict(qber, aborted):
    if aborted:
        st.error(f"🚨 QBER = {qber:.1%} is above the {qkd.QBER_LIMIT:.0%} limit: someone (or something) "
                 "disturbed the photons. The key is thrown away.")
    else:
        st.success(f"✅ QBER = {qber:.1%} is below the {qkd.QBER_LIMIT:.0%} limit: the key is accepted.")


# ---------------------------------------------------------------- header
st.title("🔐 QKD Lab: making a secret key with quantum physics")
st.caption("**Simulation** (NumPy Born-rule model), not a hardware or optical experiment. "
           "Every run is reproducible from its seed.")
st.markdown(
    "**Flow:** Alice prepares photons → channel (noise, possible Eve) → Bob measures → "
    "bases compared in public → **sifting** → **QBER check** → shared key → message encrypted with the key"
)

with st.sidebar:
    st.header("Run settings")
    seed = st.number_input("Random seed", 0, 10_000, 7, help="Same seed = same result, so runs can be repeated.")
    st.divider()
    st.markdown("**The 4 photons**")
    st.markdown("| basis | bit 0 | bit 1 |\n|---|---|---|\n| ➕ | `|` | `—` |\n| ✖️ | `/` | `\\` |")
    st.markdown("Right filter → exact bit. Wrong filter → 50/50 coin toss **and the photon changes**.")
    st.divider()
    with st.expander("Glossary"):
        st.markdown(
            "- **Basis**: which pair of directions is used, ➕ (| —) or ✖️ (/ \\).\n"
            "- **Sifting**: keep only positions where Alice's and Bob's bases matched.\n"
            "- **QBER**: quantum bit error rate = wrong bits ÷ compared bits.\n"
            "- **Intercept-resend**: Eve measures each photon and sends a new one.\n"
            "- **CHSH S**: Bell-test number. Quantum pairs give 2.83; anything classical gives ≤ 2.\n"
            "- **One-time pad**: message XOR key. Unbreakable if the key is secret and used once.\n"
            "- **Trusted node**: a relay that sees the key and passes it on; it must be trusted."
        )

tabs = st.tabs(["① BB84", "② Eve & noise: QBER study", "③ B92 & E91", "④ Quantum randomness",
                "⑤ Secure network (any scenario)", "📋 Assumptions & record"])

# ---------------------------------------------------------------- 1. BB84
with tabs[0]:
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
    role[r["keep"]] = "🔑 key"
    df = pd.DataFrame({
        "#": np.arange(1, n + 1),
        "Alice bit": r["a_bits"],
        "Alice basis": [BASIS[b] for b in r["a_bases"]],
        "Photon sent": qkd.photon_symbol(r["sent"]),
        "Eve filter": [BASIS[b] if t else "" for b, t in zip(r["e_bases"], r["tapped"])],
        "Photon after Eve": [s if t else "" for s, t in zip(qkd.photon_symbol(r["after_eve"]), r["tapped"])],
        "Noise flip": ["⚡" if f else "" for f in r["flipped"]],
        "Bob basis": [BASIS[b] for b in r["b_bases"]],
        "Bob bit": r["b_bits"],
        "Bases match": ["✅" if m else "❌" for m in r["match"]],
        "Use": role,
        "Error": ["❗" if (m and e) else "" for m, e in zip(r["match"], r["err"])],
    })

    def shade(row):
        if row["Use"].startswith("dropped"):
            return ["color: #999"] * len(row)
        if row["Error"]:
            return ["background-color: #ffd9d9"] * len(row)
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
                   "Real links check thousands of bits; see tab ②.")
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

# ---------------------------------------------------------------- 2. QBER study
with tabs[1]:
    st.subheader("QBER study: channel noise vs deliberate eavesdropping")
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
    for e, lab, col in [(0.0, "noise only", "#2b6cb0"), (1.0, "noise + Eve (all photons)", "#c53030")]:
        d = noise_df[noise_df.eve == e]
        ax[0].errorbar(d.noise, d.qber_mean, yerr=d.qber_std, marker="o", capsize=3, label=lab, color=col)
    ax[0].plot([0, pmax], [0, pmax], ":", color="gray", label="QBER = p")
    ax[0].axhline(qkd.QBER_LIMIT, ls="--", color="k", lw=1, label="11 % abort limit")
    ax[0].set(xlabel="channel flip probability p", ylabel="QBER", title="QBER vs channel noise")
    ax[0].legend(fontsize=8)
    ax[1].errorbar(eve_df.eve_fraction, eve_df.qber_mean, yerr=eve_df.qber_std, marker="o", capsize=3,
                   color="#c53030", label="measured")
    ax[1].plot([0, 1], [0, 0.25], ":", color="gray", label="theory: fraction / 4")
    ax[1].axhline(qkd.QBER_LIMIT, ls="--", color="k", lw=1)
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
    st.subheader("🔍 Who caused the errors: noise or a spy?")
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
        st.error(f"🕵️ **Suspected eavesdropper.** {diag['errors']} errors in {diag['checked']} checked bits is far more "
                 f"than this wire's usual {diag['baseline']:.1%} can explain. About {diag['eve_estimate']:.0%} of the "
                 "photons look intercepted. Link blocked.")
    elif diag["qber"] > qkd.QBER_LIMIT:
        st.warning("🔧 **Channel too noisy.** The errors match this wire's usual noise (no sign of a spy), "
                   "but there are too many to make a secure key. Fix or replace the link.")
    else:
        st.success("✅ **Normal channel noise.** The errors are what this wire usually produces.")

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
    ax.plot(det.eve_fraction, det.flagged_as_spy, "o-", color="#c53030", label="flagged by baseline test")
    ax.plot(det.eve_fraction, det.qber_over_11, "s--", color="gray", label="caught by 11 % rule alone")
    ax.set(xlabel="fraction of photons Eve taps", ylabel="share of 40 runs", ylim=(-0.05, 1.05),
           title=f"Detection power on a wire with {dn:.0%} usual noise ({dph} photons)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    st.pyplot(fig)
    st.caption(f"False-alarm rate with no Eve: {det.flagged_as_spy.iloc[0]:.0%} (expected ≈ 1 %). "
               "**Limit:** a fault that suddenly makes the fibre noisier than its calibration also exceeds the "
               "baseline and is flagged the same way; QBER alone cannot tell a new fault from a spy, so the "
               "safe response is the same: stop and inspect the link.")

# ---------------------------------------------------------------- 3. B92 & E91
with tabs[2]:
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
            st.error("🚨 S ≤ 2: the pairs are no longer entangled. Someone measured them. Key discarded.")
        else:
            st.success("✅ S > 2: the pairs are still entangled, so nobody looked. Key accepted.")
        fig, ax = plt.subplots(figsize=(5.5, 1.3))
        ax.barh([0], [e["S"]], color="#6b46c1" if not e["aborted"] else "#c53030")
        ax.axvline(2, color="k", ls="--", lw=1)
        ax.axvline(2 * np.sqrt(2), color="gray", ls=":", lw=1)
        ax.text(2.02, 0.3, "classical limit 2", fontsize=8)
        ax.text(2.6, -0.45, "quantum max 2.83", fontsize=8, color="gray")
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

# ---------------------------------------------------------------- 4. QRNG
with tabs[3]:
    st.subheader("Quantum random number generator")
    st.markdown("Prepare `/` and measure with the ➕ filter: the answer is a perfect 50/50 coin toss. "
                "Tilt the source to see the statistical checks catch a biased generator.")
    c1, c2 = st.columns(2)
    qn = c1.select_slider("Bits", [1024, 4096, 16384, 65536], 16384)
    tilt = c2.slider("Source tilt (deg), 0 = fair", 0.0, 15.0, 0.0, 0.5)
    bits = qkd.qrng(qn, tilt=tilt, seed=int(seed))
    tests = pd.DataFrame(qkd.randomness_tests(bits))
    tests["result"] = np.where(tests.passed, "✅ pass", "❌ fail")
    l, rr = st.columns([1, 2])
    side = 64
    l.image(bits[: side * side].reshape(-1, side).astype(np.uint8) * 255, width=256,
            caption="first 4096 bits (white = 1)", clamp=True)
    rr.dataframe(tests[["test", "statistic", "p_value", "result"]], hide_index=True, width="stretch",
                 column_config={"p_value": st.column_config.NumberColumn(format="%.4f")})
    rr.caption("Pass if p ≥ 0.01. These are basic checks, not a full NIST SP 800-22 certification. "
               "In this simulation the randomness comes from NumPy's generator; on real hardware it "
               "would come from the photon measurement itself.")
    rr.download_button("Download bits (.txt)", "".join(map(str, bits)), "qrng_bits.txt")

# ---------------------------------------------------------------- 5. network
with tabs[4]:
    st.subheader("Secure communication over a trusted-node network")
    st.markdown("Type in **any scenario**: who sends, who receives, which relays sit in between, "
                "how noisy each link is and where an attacker might be.")
    c1, c2, c3 = st.columns(3)
    sender = c1.text_input("Sender", "Alice")
    receiver = c2.text_input("Receiver", "Bob")
    relays_txt = c3.text_input("Relays in between (comma separated, may be empty)", "Relay 1")
    message = st.text_area("Secret message", "Meet at gate 3 at 09:00.", max_chars=500)
    relays = [s.strip() for s in relays_txt.split(",") if s.strip()]
    nodes = [sender.strip() or "Sender"] + relays + [receiver.strip() or "Receiver"]
    link_names = [f"{nodes[i]} → {nodes[i + 1]}" for i in range(len(nodes) - 1)]

    st.markdown("**Usual noise on each link** (the link is calibrated at this level with no attacker)")
    ncols = st.columns(len(link_names))
    link_noise = [ncols[i].slider(link_names[i], 0.0, 0.15, 0.0, 0.01, key=f"ln{i}")
                  for i in range(len(link_names))]
    c1, c2, c3, c4 = st.columns(4)
    eve_choice = c1.selectbox("Attacker (Eve) on link", ["none"] + link_names)
    eve_frac = c2.slider("Eve taps this fraction  ", 0.0, 1.0, 1.0, 0.25)
    correct = c3.checkbox("Error correction + privacy amplification", True,
                          help="Fix the bits noise flipped, then shrink the key so Eve's partial knowledge is useless.")
    ignore = c4.checkbox("Ignore the alarm (unsafe, to see what happens)")
    eve_link = None if eve_choice == "none" else link_names.index(eve_choice)

    @st.cache_data
    def link_baseline(noise, seed):
        return qkd.calibrate(noise, seed=seed + 999)

    baselines = [link_baseline(p, int(seed) + 31 * i) for i, p in enumerate(link_noise)]
    net = qkd.relay_network(nodes, message or " ", link_noise, eve_link, eve_frac, seed=int(seed),
                            ignore_alarm=ignore, correct=correct, baselines=baselines)

    def link_status(l):
        if l["diag"]["suspect"]:
            return f"🕵️ suspected spy (~{l['diag']['eve_estimate']:.0%} tapped): blocked"
        if l["run"]["aborted"]:
            return "🔧 too noisy (QBER > 11 %, matches usual noise)"
        if l["post"] is not None and not l["post"]["ok"]:
            return "⚠️ too noisy to distil a secure key"
        return "✅ key OK"

    dot = ["digraph{rankdir=LR; node[shape=box style=rounded fontname=Helvetica];"]
    for i, l in enumerate(net["links"]):
        rr_ = l["run"]
        color = "red" if l["failed"] else "darkgreen"
        lab = f"QBER {rr_['qber']:.1%}" + ("\\n👁 Eve" if eve_link == i else "")
        dot.append(f'"{l["frm"]}"->"{l["to"]}"[label="{lab}" color={color} fontcolor={color}];')
    dot.append("}")
    st.graphviz_chart("".join(dot))

    st.dataframe(pd.DataFrame([{
        "Link": f"{l['frm']} → {l['to']}", "Photons": l["run"]["n"], "Sifted": l["run"]["sifted"],
        "Checked": l["run"]["check"].size, "Usual QBER (calibrated)": f"{l['diag']['baseline']:.1%}",
        "QBER": f"{l['run']['qber']:.1%}", "p (noise alone)": f"{l['diag']['p_value']:.2g}",
        "Raw key": l["run"]["key_alice"].size,
        "Errors fixed": l["post"]["fixed"] if l["post"] else None,
        "Parity bits leaked": l["post"]["leaked"] if l["post"] else None,
        "Final secret key": l["post"]["final"] if l["post"] else None,
        "Status": link_status(l),
    } for l in net["links"]]), hide_index=True, width="stretch")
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
            "⚠️ **Trusted-node assumption:** every relay sees the keys in the clear, so every relay "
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
        st.error(f"🚨 Message **not sent**. {why}.")
    elif not net["ok"]:
        st.warning("The alarm was ignored. The receiver decrypts with a damaged key:")
        st.code(net["received"])
    elif net["received"] == message:
        st.success(f"✅ {nodes[-1]} decrypted: “{net['received']}”")
    else:
        st.warning("All links passed, but noise left a few key bits different, so parts of the message are "
                   "garbled. Turn on **error correction + privacy amplification** to fix this.")
        st.code(net["received"])

# ---------------------------------------------------------------- 6. record
with tabs[5]:
    st.subheader("What is simulated, and how")
    st.markdown(f"""
- **Type of output:** software simulation. No optical hardware; no claim of real-world security.
- **Simulator:** custom NumPy model in `qkd.py` (Python {platform.python_version()}, NumPy {np.__version__},
  SciPy {scipy.__version__}). The E91 correlation formula is cross-checked against a PennyLane Bell-state
  circuit in `test_qkd.py`.
- **Photons:** ideal single photons as polarisation angles. Measurement uses the Born rule
  P(bit 0) = cos²(photon angle − filter angle).
- **Channel noise:** bit-flip channel with probability p (no loss, no dark counts, no multi-photon pulses).
- **Eve:** intercept-resend with a random ➕/✖️ filter on a chosen fraction of photons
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
