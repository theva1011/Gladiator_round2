"""Reproduce every number and figure in REPORT.md. Run: python run_study.py
Writes raw results to results/ (CSV, JSON) and figures to results/ (PNG)."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import qkd  # noqa: E402

OUT = Path(__file__).parent / "results"
OUT.mkdir(exist_ok=True)
N, REPEATS, SEED = 4000, 30, 2026
NOISES = np.round(np.linspace(0, 0.2, 11), 3)
EVES = np.round(np.linspace(0, 1, 11), 2)

config = dict(photons_per_run=N, repeats=REPEATS, seed=SEED, noises=NOISES.tolist(), eve_fractions=EVES.tolist(),
              qber_limit=qkd.QBER_LIMIT, check_share=0.5, simulator="qkd.py (NumPy Born-rule model)")
(OUT / "config.json").write_text(json.dumps(config, indent=2))

# 1. QBER vs channel noise, with and without Eve, for all three protocols
rows = []
for proto in ["BB84", "B92", "E91"]:
    for eve in [0.0, 1.0]:
        rows += qkd.qber_sweep(proto, NOISES, eve, N, REPEATS, SEED)
noise_df = pd.DataFrame(rows)
noise_df.to_csv(OUT / "qber_vs_noise.csv", index=False)

# 2. QBER vs fraction of photons Eve taps (BB84, no noise)
erows = []
for f in EVES:
    q = [qkd.bb84(N, eve=f, seed=SEED + 31 * k + int(f * 100))["qber_true"] for k in range(REPEATS)]
    det = [qkd.bb84(N, eve=f, seed=SEED + 31 * k + int(f * 100))["aborted"] for k in range(REPEATS)]
    erows.append(dict(eve_fraction=float(f), qber_mean=float(np.mean(q)), qber_std=float(np.std(q)),
                      detection_rate=float(np.mean(det))))
eve_df = pd.DataFrame(erows)
eve_df.to_csv(OUT / "qber_vs_eve.csv", index=False)

# 3. Protocol comparison
comp = []
for proto, fn in [("BB84", qkd.bb84), ("B92", qkd.b92), ("E91", qkd.e91)]:
    for eve in [0.0, 1.0]:
        runs = [fn(N * 5, eve=eve, seed=SEED + k) for k in range(REPEATS)]
        q = [r.get("qber_true", r["qber"]) for r in runs]
        row = dict(protocol=proto, eve=eve, kept_fraction=float(np.mean([r["sifted"] / r["n"] for r in runs])),
                   qber_mean=float(np.mean(q)), qber_std=float(np.std(q)),
                   aborted_rate=float(np.mean([r["aborted"] for r in runs])))
        if proto == "E91":
            row.update(chsh_mean=float(np.mean([r["S"] for r in runs])), chsh_std=float(np.std([r["S"] for r in runs])))
        comp.append(row)
comp_df = pd.DataFrame(comp)
comp_df.to_csv(OUT / "protocol_comparison.csv", index=False)

# 4. QRNG checks, fair and biased sources
qrows = []
for tilt in [0.0, 2.0, 5.0, 10.0]:
    for t in qkd.randomness_tests(qkd.qrng(100_000, tilt=tilt, seed=SEED)):
        qrows.append(dict(tilt_deg=tilt, **t))
qrng_df = pd.DataFrame(qrows)
qrng_df.to_csv(OUT / "qrng_tests.csv", index=False)

# 5. One sample BB84 run (raw and sifted keys) as evidence
r = qkd.bb84(32, seed=SEED)
pd.DataFrame(dict(alice_bit=r["a_bits"], alice_basis=qkd.BASIS_NAME[r["a_bases"]], photon=qkd.photon_symbol(r["sent"]),
                  bob_basis=qkd.BASIS_NAME[r["b_bases"]], bob_bit=r["b_bits"], bases_match=r["match"])
             ).to_csv(OUT / "bb84_sample_run.csv", index_label="position")

# 5b. Error correction + privacy amplification vs noise (BB84, 8000 photons)
ecrows = []
for p in [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]:
    posts = [qkd.distil(qkd.bb84(8000, noise=p, seed=SEED + k), np.random.default_rng(SEED + k))
             for k in range(REPEATS)]
    ecrows.append(dict(noise=p, success_rate=float(np.mean([d["ok"] for d in posts])),
                       errors_fixed=float(np.mean([d["fixed"] for d in posts])),
                       residual_errors=float(np.mean([d["residual"] for d in posts])),
                       leaked_over_raw=float(np.mean([d["leaked"] / d["raw"] for d in posts])),
                       final_over_raw=float(np.mean([d["final"] / d["raw"] for d in posts]))))
ec_df = pd.DataFrame(ecrows)
ec_df.to_csv(OUT / "error_correction.csv", index=False)

# 5c. Noise or spy? Baseline diagnosis vs the 11 % rule alone (4000 photons, 100 runs per point)
drows = []
for noise in [0.0, 0.03, 0.08]:
    base = qkd.calibrate(noise, seed=SEED + 999)
    for f in [0.0, 0.05, 0.1, 0.2, 0.3, 0.5]:
        ds = [qkd.diagnose(qkd.bb84(N, eve=f, noise=noise, seed=SEED + 17 * k + int(f * 100)), base) for k in range(100)]
        flagged = [d["eve_estimate"] for d in ds if d["suspect"]]
        drows.append(dict(noise=noise, baseline=base, eve_fraction=f,
                          flagged_as_spy=float(np.mean([d["suspect"] for d in ds])),
                          caught_by_11pct_rule=float(np.mean([d["qber"] > qkd.QBER_LIMIT for d in ds])),
                          mean_eve_estimate=float(np.mean(flagged)) if flagged else 0.0))
diag_df = pd.DataFrame(drows)
diag_df.to_csv(OUT / "noise_or_spy.csv", index=False)

# 6. Trusted-node example
net_raw = qkd.relay_network(["Sender", "Relay A", "Relay B", "Receiver"], "QKD relay test message",
                            [0.0, 0.03, 0.0], seed=SEED, correct=False)
net = qkd.relay_network(["Sender", "Relay A", "Relay B", "Receiver"], "QKD relay test message", [0.0, 0.03, 0.0],
                        seed=SEED)
net_eve = qkd.relay_network(["Sender", "Relay A", "Relay B", "Receiver"], "QKD relay test message",
                            [0.0, 0.03, 0.0], eve_link=1, seed=SEED)
(OUT / "relay_example.json").write_text(json.dumps(dict(
    raw_key_no_correction=dict(link_qber=[l["run"]["qber"] for l in net_raw["links"]], ok=net_raw["ok"],
                               key_errors=net_raw["key_errors"], received=net_raw["received"]),
    with_correction=dict(link_qber=[l["run"]["qber"] for l in net["links"]], ok=net["ok"], key_errors=net["key_errors"],
               received=net["received"]),
    eve_on_link_2=dict(link_qber=[l["run"]["qber"] for l in net_eve["links"]], ok=net_eve["ok"],
                       delivered=net_eve["delivered"])), indent=2))

# Figures
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
colors = {"BB84": "#2b6cb0", "B92": "#2f855a", "E91": "#6b46c1"}
for proto in ["BB84", "B92", "E91"]:
    for eve, ls in [(0.0, "-"), (1.0, "--")]:
        d = noise_df[(noise_df.protocol == proto) & (noise_df.eve == eve)]
        ax[0].errorbar(d.noise, d.qber_mean, yerr=d.qber_std, ls=ls, marker="o", ms=3, capsize=2,
                       color=colors[proto], label=f"{proto}{' + Eve' if eve else ''}")
ax[0].axhline(qkd.QBER_LIMIT, color="k", lw=1, ls=":", label="11 % limit")
ax[0].set(xlabel="channel flip probability p", ylabel="QBER", title="QBER vs noise (solid) and with Eve (dashed)")
ax[0].legend(fontsize=7, ncol=2)
ax[1].errorbar(eve_df.eve_fraction, eve_df.qber_mean, yerr=eve_df.qber_std, marker="o", capsize=3, color="#c53030",
               label="BB84 measured")
ax[1].plot([0, 1], [0, 0.25], ":", color="gray", label="theory f/4")
ax[1].plot(eve_df.eve_fraction, eve_df.detection_rate * 0.25, "s-", ms=3, color="#dd6b20", alpha=0.6,
           label="detection rate (×0.25 scale)")
ax[1].axhline(qkd.QBER_LIMIT, color="k", lw=1, ls=":")
ax[1].set(xlabel="fraction of photons Eve taps", ylabel="QBER", title="BB84: QBER vs eavesdropping")
ax[1].legend(fontsize=7)
e91 = comp_df[comp_df.protocol == "E91"]
ax[2].bar(["no Eve", "Eve on all"], e91.chsh_mean, yerr=e91.chsh_std, color=["#6b46c1", "#c53030"], capsize=4)
ax[2].axhline(2, color="k", ls="--", lw=1, label="classical limit 2")
ax[2].axhline(2 * np.sqrt(2), color="gray", ls=":", lw=1, label="quantum max 2.83")
ax[2].set(ylabel="CHSH S", title="E91 Bell test", ylim=(0, 3.2))
ax[2].legend(fontsize=7)
fig.tight_layout()
fig.savefig(OUT / "qber_study.png", dpi=150)

print(comp_df.round(4).to_string(index=False))
print(eve_df.round(4).to_string(index=False))
print(qrng_df[["tilt_deg", "test", "p_value", "passed"]].round(4).to_string(index=False))
print(ec_df.round(3).to_string(index=False))
print(diag_df.round(3).to_string(index=False))
print(open(OUT / "relay_example.json").read())
