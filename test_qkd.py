"""Reference test cases for qkd.py. Run: python test_qkd.py  (or: pytest test_qkd.py)"""
import numpy as np

import qkd

N = 20000


def near(x, target, tol):
    assert abs(x - target) <= tol, f"{x:.4f} not within {tol} of {target}"


def test_bb84_ideal():
    r = qkd.bb84(N, seed=1)
    assert r["qber_true"] == 0.0 and not r["aborted"]
    assert np.array_equal(r["key_alice"], r["key_bob"])
    near(r["sifted"] / N, 0.5, 0.02)  # bases match half the time


def test_bb84_eve_gives_25_percent():
    r = qkd.bb84(N, eve=1.0, seed=2)
    near(r["qber_true"], 0.25, 0.015)
    assert r["aborted"]
    near(qkd.bb84(N, eve=0.4, seed=3)["qber_true"], 0.10, 0.015)  # QBER = eve / 4


def test_bb84_noise_gives_p():
    near(qkd.bb84(N, noise=0.05, seed=4)["qber_true"], 0.05, 0.01)


def test_b92():
    r = qkd.b92(N, seed=5)
    near(r["sifted"] / N, 0.25, 0.015)  # only conclusive clicks are kept
    assert r["qber_true"] == 0.0
    assert qkd.b92(N, eve=1.0, seed=6)["qber_true"] > qkd.QBER_LIMIT


def test_e91_bell_violation():
    r = qkd.e91(4 * N, seed=7)
    near(r["S"], 2 * np.sqrt(2), 0.1)  # quantum maximum 2.83 > 2
    assert r["qber"] == 0.0 and not r["aborted"]
    r = qkd.e91(4 * N, eve=1.0, seed=8)
    near(r["S"], np.sqrt(2), 0.1)  # Eve breaks entanglement: S drops to 1.41 <= 2
    assert r["aborted"]
    near(r["qber"], 0.25, 0.02)


def test_e91_matches_pennylane():
    """Cross-check the simulator's correlation formula cos(2(a-b)) with a PennyLane Bell circuit."""
    try:
        import pennylane as qml
    except ImportError:
        print("  (PennyLane not installed: skipped)")
        return
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def corr(a, b):
        qml.Hadamard(0)
        qml.CNOT([0, 1])
        qml.RY(-2 * np.radians(a), wires=0)
        qml.RY(-2 * np.radians(b), wires=1)
        return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))

    for a in qkd.E91_ALICE:
        for b in qkd.E91_BOB:
            near(float(corr(a, b)), np.cos(np.radians(2 * (a - b))), 1e-9)


def test_qrng():
    fair = qkd.randomness_tests(qkd.qrng(N, seed=9))
    assert all(t["passed"] for t in fair), fair
    biased = qkd.randomness_tests(qkd.qrng(N, tilt=10, seed=10))
    assert not biased[0]["passed"]  # monobit catches a 10 deg tilt


def test_relay_and_otp():
    nodes = ["A", "R1", "R2", "B"]
    r = qkd.relay_network(nodes, "hello quantum", [0, 0, 0], seed=11)
    assert r["ok"] and r["received"] == "hello quantum" and r["key_errors"] == 0
    assert qkd.bits_to_text(r["cipher"]) != "hello quantum"
    r = qkd.relay_network(nodes, "hello quantum", [0, 0, 0], eve_link=1, seed=12)
    assert not r["ok"] and r["received"] is None
    assert r["links"][1]["run"]["aborted"] and not r["links"][0]["run"]["aborted"]


def test_error_correction_and_privacy_amplification():
    r = qkd.bb84(8000, noise=0.05, seed=13)
    post = qkd.distil(r, np.random.default_rng(14))
    assert post["ok"] and post["residual"] == 0 and post["fixed"] > 0
    assert np.array_equal(post["ka"], post["kb"])
    assert post["final"] < post["raw"] - post["leaked"]  # key shrinks by at least the leaked parities
    msg = "Noisy links still deliver this message intact."
    net = qkd.relay_network(["A", "R", "B"], msg, [0.03, 0.05], seed=15)
    assert net["ok"] and net["key_errors"] == 0 and net["received"] == msg


def test_noise_or_spy_diagnosis():
    base = qkd.calibrate(0.03, seed=20)
    clean = [qkd.diagnose(qkd.bb84(4000, noise=0.03, seed=s), base)["suspect"] for s in range(100)]
    assert np.mean(clean) <= 0.05  # false alarms about alpha = 1 %
    d = qkd.diagnose(qkd.bb84(4000, noise=0.03, eve=0.4, seed=21), base)
    assert d["suspect"] and d["cause"] == "suspected eavesdropper"
    near(d["eve_estimate"], 0.4, 0.1)  # QBER = baseline + f/4 (1 - 2 baseline)
    noisy = qkd.diagnose(qkd.bb84(4000, noise=0.15, seed=22), qkd.calibrate(0.15, seed=23))
    assert not noisy["suspect"] and noisy["cause"].startswith("channel too noisy")
    # Eve taps only 10 %: QBER stays under 11 %, but the excess over the baseline blocks the link
    net = qkd.relay_network(["A", "B"], "hi", [0.0], eve_link=0, eve=0.1, seed=24, baselines=[0.0])
    assert not net["links"][0]["run"]["aborted"] and net["links"][0]["diag"]["suspect"] and not net["ok"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
    print("all tests passed")
