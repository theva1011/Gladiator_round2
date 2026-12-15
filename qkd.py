"""Quantum key distribution simulator: BB84, B92, E91, QRNG and a trusted-node relay.

This is a SIMULATION written in NumPy, not a hardware experiment.

Model
-----
A photon is a polarisation angle in degrees:
    "+" basis: 0 deg  = |  = bit 0,   90 deg = -- = bit 1
    "x" basis: 45 deg = /  = bit 0,  135 deg = \\ = bit 1
A filter at angle phi returns bit 0 with probability cos^2(theta - phi)
(Born rule, the same as Malus's law) and leaves the photon at phi + 90*bit.
Same basis -> the bit is read exactly. Other basis -> 50/50 and the photon changes.

Channel noise is a bit-flip channel: with probability p the photon is turned 90 deg.
Eve is an intercept-resend attacker who taps a chosen fraction of the photons.
"""
import math

import numpy as np
from scipy.stats import binom, chi2

BASIS_ANGLE = np.array([0.0, 45.0])  # 0 = "+", 1 = "x"
BASIS_NAME = np.array(["+", "x"])
QBER_LIMIT = 0.11  # common BB84 abort threshold


def photon_symbol(theta):
    """Map angles to |, --, /, \\ for display."""
    names = {0: "|", 90: "—", 45: "/", 135: "\\"}
    return np.array([names.get(int(round(t)) % 180, "?") for t in np.atleast_1d(theta) % 180])


def measure(theta, phi, rng):
    """Measure photons at angle theta with a filter at angle phi. Returns (bits, new angles)."""
    theta = np.asarray(theta, float)
    p0 = np.cos(np.radians(theta - phi)) ** 2
    bits = (rng.random(theta.shape) >= p0).astype(int)
    return bits, np.asarray(phi, float) + 90.0 * bits


def add_noise(theta, p, rng):
    """Bit-flip channel: each photon is turned by 90 deg with probability p."""
    flip = rng.random(np.shape(theta)) < p
    return np.where(flip, theta + 90.0, theta), flip


def _check_sample(idx, sample, rng):
    """Split the sifted positions into a public check sample and the secret key."""
    check = idx[rng.random(idx.size) < sample]
    keep = np.setdiff1d(idx, check)
    return check, keep


def bb84(n, eve=0.0, noise=0.0, sample=0.5, seed=None):
    """One BB84 run with n photons. eve = fraction intercepted, noise = flip probability."""
    rng = np.random.default_rng(seed)
    a_bits = rng.integers(0, 2, n)
    a_bases = rng.integers(0, 2, n)
    sent = BASIS_ANGLE[a_bases] + 90.0 * a_bits

    tapped = rng.random(n) < eve
    e_bases = rng.integers(0, 2, n)
    e_bits, e_theta = measure(sent, BASIS_ANGLE[e_bases], rng)
    after_eve = np.where(tapped, e_theta, sent)  # Eve resends what she measured

    arrived, flipped = add_noise(after_eve, noise, rng)
    b_bases = rng.integers(0, 2, n)
    b_bits, _ = measure(arrived, BASIS_ANGLE[b_bases], rng)

    match = a_bases == b_bases
    idx = np.flatnonzero(match)
    check, keep = _check_sample(idx, sample, rng)
    err = a_bits != b_bits
    qber = float(err[check].mean()) if check.size else float("nan")
    # Eve knows a key bit when she tapped it with the right basis
    eve_knows = tapped & (e_bases == a_bases)
    return dict(
        protocol="BB84", n=n, eve=eve, noise=noise, sample=sample, seed=seed,
        a_bits=a_bits, a_bases=a_bases, sent=sent, tapped=tapped, e_bases=e_bases,
        e_bits=e_bits, after_eve=after_eve, flipped=flipped, arrived=arrived,
        b_bases=b_bases, b_bits=b_bits, match=match, check=check, keep=keep, err=err,
        sifted=idx.size, qber=qber,
        qber_true=float(err[idx].mean()) if idx.size else float("nan"),
        key_alice=a_bits[keep], key_bob=b_bits[keep],
        eve_info=float(eve_knows[keep].mean()) if keep.size else 0.0,
        aborted=bool(qber > QBER_LIMIT) if check.size else True,
    )


def b92(n, eve=0.0, noise=0.0, sample=0.5, seed=None):
    """B92: bit 0 -> | (0 deg), bit 1 -> / (45 deg). Bob keeps only conclusive clicks."""
    rng = np.random.default_rng(seed)
    a_bits = rng.integers(0, 2, n)
    sent = np.where(a_bits == 0, 0.0, 45.0)

    tapped = rng.random(n) < eve
    e_bases = rng.integers(0, 2, n)
    _, e_theta = measure(sent, BASIS_ANGLE[e_bases], rng)
    arrived, _ = add_noise(np.where(tapped, e_theta, sent), noise, rng)

    b_bases = rng.integers(0, 2, n)
    out, _ = measure(arrived, BASIS_ANGLE[b_bases], rng)
    # "+" filter says "--": photon was not |, so it was / -> bit 1.
    # "x" filter says "\": photon was not /, so it was | -> bit 0.
    conclusive = out == 1
    b_bits = np.where(b_bases == 0, 1, 0)
    idx = np.flatnonzero(conclusive)
    check, keep = _check_sample(idx, sample, rng)
    err = a_bits != b_bits
    qber = float(err[check].mean()) if check.size else float("nan")
    return dict(
        protocol="B92", n=n, eve=eve, noise=noise, a_bits=a_bits, sent=sent, tapped=tapped,
        b_bases=b_bases, out=out, conclusive=conclusive, b_bits=b_bits, check=check, keep=keep,
        sifted=idx.size, qber=qber,
        qber_true=float(err[idx].mean()) if idx.size else float("nan"),
        key_alice=a_bits[keep], key_bob=b_bits[keep],
        aborted=bool(qber > QBER_LIMIT) if check.size else True,
    )


E91_ALICE = np.array([0.0, 22.5, 45.0])
E91_BOB = np.array([22.5, 45.0, 67.5])
CHSH_LIMIT = 2.0  # any local (classical) model gives |S| <= 2


def correlation(a, b, a_bits, b_bits, x, y):
    """E(x, y) = P(same) - P(different) for the rounds measured at angles x and y."""
    m = (a == x) & (b == y)
    if not m.any():
        return float("nan")
    return float(np.where(a_bits[m] == b_bits[m], 1.0, -1.0).mean())


def e91(n, eve=0.0, noise=0.0, seed=None):
    """E91 with polarisation-entangled pairs |Phi+>. Ideal pairs: Alice 50/50,
    Bob agrees with probability cos^2(a - b). Eve measures a tapped pair at 0 or 45 deg,
    which collapses both photons to the same polarisation (entanglement is lost)."""
    rng = np.random.default_rng(seed)
    a = E91_ALICE[rng.integers(0, 3, n)]
    b = E91_BOB[rng.integers(0, 3, n)]

    a_bits = rng.integers(0, 2, n)
    same = rng.random(n) < np.cos(np.radians(a - b)) ** 2
    b_bits = np.where(same, a_bits, 1 - a_bits)

    tapped = rng.random(n) < eve
    pol = rng.choice([0.0, 45.0], n) + 90.0 * rng.integers(0, 2, n)
    ea, _ = measure(pol, a, rng)
    eb, _ = measure(pol, b, rng)
    a_bits = np.where(tapped, ea, a_bits)
    b_bits = np.where(tapped, eb, b_bits)

    flip = rng.random(n) < noise
    b_bits = np.where(flip, 1 - b_bits, b_bits)

    key = a == b  # 22.5/22.5 and 45/45 -> perfectly correlated when ideal
    E = lambda x, y: correlation(a, b, a_bits, b_bits, x, y)  # noqa: E731
    S = E(0.0, 22.5) - E(0.0, 67.5) + E(45.0, 22.5) + E(45.0, 67.5)
    err = a_bits != b_bits
    return dict(
        protocol="E91", n=n, eve=eve, noise=noise, a=a, b=b, a_bits=a_bits, b_bits=b_bits,
        tapped=tapped, key=key, sifted=int(key.sum()), S=float(S),
        qber=float(err[key].mean()) if key.any() else float("nan"),
        key_alice=a_bits[key], key_bob=b_bits[key],
        aborted=bool(abs(S) <= CHSH_LIMIT),
    )


def qrng(n, tilt=0.0, seed=None):
    """Quantum random bits: prepare / (45 deg), measure with the + filter -> 50/50.
    tilt (deg) skews the source to show that the statistical checks catch bias."""
    rng = np.random.default_rng(seed)
    bits, _ = measure(np.full(n, 45.0 + tilt), 0.0, rng)
    return bits


def randomness_tests(bits, alpha=0.01):
    """Simple NIST-style checks. Each returns a p-value; pass if p >= alpha."""
    bits = np.asarray(bits, int)
    n = bits.size
    s = 2 * int(bits.sum()) - n
    p_mono = math.erfc(abs(s) / math.sqrt(2 * n))

    pi = bits.mean()
    runs = 1 + int(np.count_nonzero(bits[1:] != bits[:-1]))
    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        p_runs = 0.0  # NIST: runs test not applicable when the frequency test fails
    else:
        p_runs = math.erfc(abs(runs - 2 * n * pi * (1 - pi)) / (2 * math.sqrt(2 * n) * pi * (1 - pi)))

    m = n // 4
    blocks = bits[: m * 4].reshape(m, 4) @ np.array([8, 4, 2, 1])
    counts = np.bincount(blocks, minlength=16)
    stat = float(((counts - m / 16) ** 2 / (m / 16)).sum())
    p_chi = float(chi2.sf(stat, 15))

    lag = float(np.corrcoef(bits[:-1], bits[1:])[0, 1]) if bits.std() > 0 else 1.0
    p_lag = math.erfc(abs(lag) * math.sqrt(n - 1) / math.sqrt(2))

    rows = [
        ("Frequency (monobit)", f"ones = {pi:.4f}", p_mono),
        ("Runs", f"runs = {runs}", p_runs),
        ("Chi-square, 4-bit blocks", f"chi2 = {stat:.1f} (15 dof)", p_chi),
        ("Serial correlation (lag 1)", f"r = {lag:+.4f}", p_lag),
    ]
    return [dict(test=t, statistic=v, p_value=p, passed=p >= alpha) for t, v, p in rows]


def text_to_bits(text):
    return np.unpackbits(np.frombuffer(text.encode("utf-8"), np.uint8)).astype(int)


def bits_to_text(bits):
    return np.packbits(np.asarray(bits, np.uint8)).tobytes().decode("utf-8", errors="replace")


def otp(bits, key):
    """One-time pad: XOR the message bits with the key bits (key must be at least as long)."""
    return np.bitwise_xor(bits, key[: len(bits)])


def calibrate(noise, n=100000, seed=None):
    """Measure a link's normal QBER with no attacker (done once, while the link is known to be safe)."""
    return bb84(n, noise=noise, seed=seed)["qber_true"]


def diagnose(run, baseline, alpha=0.01):
    """Noise or spy? QBER alone cannot tell, so compare it with the link's calibrated baseline.
    One-sided binomial test: p_value = P(at least this many errors | only the usual noise).
    A tiny p_value means more errors than the channel's own noise explains -> suspected eavesdropper.
    Intercept-resend on a fraction f adds f/4 * (1 - 2*baseline) to the QBER, which gives an estimate of f.
    Limit: a sudden new fault in the fibre also raises errors above the baseline and is flagged the same way."""
    k = int(run["err"][run["check"]].sum())
    m = int(run["check"].size)
    q = k / m if m else float("nan")
    p_value = float(binom.sf(k - 1, m, min(max(baseline, 1e-6), 0.5))) if m else 1.0
    excess = max(0.0, q - baseline) if m else 0.0
    suspect = p_value < alpha
    if suspect:
        cause = "suspected eavesdropper"
    elif q > QBER_LIMIT:
        cause = "channel too noisy (errors match its usual noise)"
    else:
        cause = "normal channel noise"
    return dict(errors=k, checked=m, qber=q, baseline=baseline, p_value=p_value, excess=excess,
                eve_estimate=min(1.0, 4 * excess / (1 - 2 * min(baseline, 0.49))) if suspect else 0.0,
                suspect=suspect, cause=cause)


def binary_entropy(q):
    q = min(max(q, 1e-12), 1 - 1e-12)
    return -q * math.log2(q) - (1 - q) * math.log2(1 - q)


def reconcile(ka, kb, qber, rng, passes=4, verify_bits=32):
    """Error correction (a simple Cascade-style BINARY protocol).
    Each pass shuffles the key the same way on both sides (public permutation), splits it into
    blocks, compares block parities in public and binary-searches every odd block to fix one error.
    Every announced parity is one bit leaked to Eve. A final random-parity check verifies the keys.
    Returns (corrected Bob key, bits leaked, errors fixed, verified)."""
    kb = kb.copy()
    n = ka.size
    leaked = fixed = 0
    k0 = max(4, int(0.73 / max(qber, 0.01)))  # standard first-pass block size
    # Passes with growing blocks, then clean-up passes (an even number of errors in one block
    # hides itself, so reshuffle until two passes in a row find nothing).
    sizes = [k0 * 2 ** p for p in range(passes)] + [2 * k0] * 30
    clean = 0
    for p, k in enumerate(sizes):
        if p >= passes and clean >= 2:
            break
        before = fixed
        perm = rng.permutation(n) if p else np.arange(n)
        a, b = ka[perm], kb[perm]
        for start in range(0, n, k):
            lo, hi = start, min(start + k, n)
            leaked += 1
            if a[lo:hi].sum() % 2 == b[lo:hi].sum() % 2:
                continue
            while hi - lo > 1:  # binary search for the wrong bit
                mid = (lo + hi) // 2
                leaked += 1
                if a[lo:mid].sum() % 2 != b[lo:mid].sum() % 2:
                    hi = mid
                else:
                    lo = mid
            b[lo] ^= 1
            fixed += 1
        kb[perm] = b
        clean = clean + 1 if fixed == before else 0
    checks = rng.integers(0, 2, (verify_bits, n))
    verified = bool(np.array_equal(checks @ ka % 2, checks @ kb % 2))
    return kb, leaked + verify_bits, fixed, verified


def privacy_amplification(key, out_len, rng):
    """Universal hashing: multiply the key by a public random binary matrix (mod 2).
    Shrinks the key so that Eve's partial knowledge and the leaked parities are washed out."""
    m = rng.integers(0, 2, (out_len, key.size))
    return (m @ key) % 2


def distil(r, rng, safety=16):
    """Turn one BB84 run into a final secret key: error correction, then privacy amplification.
    Final length = raw * (1 - h(QBER)) - leaked - safety (asymptotic BB84 bound with the real leak)."""
    ka, kb = r["key_alice"], r["key_bob"]
    kb_fixed, leaked, fixed, verified = reconcile(ka, kb, r["qber"], rng)
    final = int(ka.size * (1 - binary_entropy(r["qber"]))) - leaked - safety
    out = dict(raw=ka.size, leaked=leaked, fixed=fixed, residual=int((ka != kb_fixed).sum()),
               final=max(final, 0), verified=verified, ok=final > 0 and verified)
    if out["ok"]:
        seed = int(rng.integers(2**31))  # announced in public; both sides build the same matrix
        out["ka"] = privacy_amplification(ka, final, np.random.default_rng(seed))
        out["kb"] = privacy_amplification(kb_fixed, final, np.random.default_rng(seed))
    return out


def relay_network(nodes, message, link_noise, eve_link=None, eve=1.0, sample=0.5, seed=None,
                  ignore_alarm=False, correct=True, baselines=None):
    """Trusted-node chain nodes[0] -> ... -> nodes[-1]. Each link runs BB84 and, if correct=True,
    error correction + privacy amplification on links that pass the QBER check.
    baselines: each link's calibrated normal QBER; if given, every link is diagnosed (noise or spy)
    and a link with a suspected eavesdropper is blocked even when its QBER is under 11 %.
    Every relay announces (key from left) XOR (key to right) in public; the receiver XORs
    these into its own key to recover the sender's key. Relays see keys, so they must be trusted."""
    msg = text_to_bits(message)
    L = msg.size
    links = []
    for i in range(len(nodes) - 1):
        n = int(math.ceil(L / (0.5 * (1 - sample)) * (2.0 if correct else 1.3))) + 256
        s = None if seed is None else seed + 101 * i
        while True:
            r = bb84(n, eve=eve if eve_link == i else 0.0, noise=link_noise[i], sample=sample, seed=s)
            post = None
            if correct and not r["aborted"]:
                post = distil(r, np.random.default_rng(None if s is None else s + 7))
            if post is not None and post["ok"] and post["final"] >= L:
                ka, kb = post["ka"], post["kb"]
                break
            if post is not None and post["final"] > 0 and not post["verified"] and n < 1_000_000:
                n *= 2  # rare: an error slipped through correction; run the link again
                s = None if s is None else s + 1
                continue
            no_key = post is None or not post["ok"]  # aborted, uncorrected, or too noisy to distil
            if no_key and r["key_alice"].size >= L:
                ka, kb = r["key_alice"], r["key_bob"]  # raw key: only used if the alarm is ignored
                break
            n *= 2
        diag = diagnose(r, baselines[i]) if baselines is not None else None
        failed = r["aborted"] or (post is not None and not post["ok"]) or bool(diag and diag["suspect"])
        links.append(dict(frm=nodes[i], to=nodes[i + 1], run=r, post=post, diag=diag, failed=failed,
                          ka=ka[:L], kb=kb[:L]))

    announcements = [links[j - 1]["kb"] ^ links[j]["ka"] for j in range(1, len(links))]
    recv_key = links[-1]["kb"].copy()
    for ann in announcements:
        recv_key ^= ann
    send_key = links[0]["ka"]
    ok = not any(l["failed"] for l in links)
    cipher = otp(msg, send_key)
    delivered = ok or ignore_alarm
    out_bits = otp(cipher, recv_key) if delivered else None
    return dict(
        nodes=nodes, links=links, announcements=announcements, msg_bits=msg, cipher=cipher,
        send_key=send_key, recv_key=recv_key, key_errors=int((send_key != recv_key).sum()),
        ok=ok, delivered=delivered,
        received=bits_to_text(out_bits) if delivered else None,
    )


def qber_sweep(protocol, noises, eve, n=4000, repeats=20, seed=0):
    """Mean and std of the true QBER over repeated runs, for each noise level."""
    fn = {"BB84": bb84, "B92": b92, "E91": e91}[protocol]
    key = "qber" if protocol == "E91" else "qber_true"
    rows = []
    for p in noises:
        q = [fn(n, eve=eve, noise=p, seed=seed + 1000 * k + int(round(p * 1e4)))[key]
             for k in range(repeats)]
        rows.append(dict(protocol=protocol, noise=float(p), eve=eve, n=n, repeats=repeats,
                         qber_mean=float(np.mean(q)), qber_std=float(np.std(q))))
    return rows
