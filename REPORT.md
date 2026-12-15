# Technical report: QKD Lab

**Type of output:** software simulation. This is not a hardware or optical experiment, and it makes no claim of real-world security.
**Simulator:** a custom NumPy model in `qkd.py`, using Python 3.12, NumPy and SciPy. The E91 correlation formula is cross-checked against a PennyLane 0.45 Bell-state circuit (`test_qkd.py`).
**Reproduce:** `python run_study.py` rewrites every number and figure below into `results/`. The configuration is in `results/config.json`: 4,000 photons per run, 30 repeats per point, seed 2026.

---

## 0. Model and assumptions (shared by all protocols)

| Item | Choice |
|---|---|
| Photon | An ideal single photon, stored as a polarisation angle: ➕ basis `|` 0° = 0, `—` 90° = 1; ✖️ basis `/` 45° = 0, `\` 135° = 1 |
| Measurement | Born rule, P(bit 0) = cos²(photon − filter). Afterwards the photon sits at the filter angle + 90°·bit. Same basis → exact bit; other basis → 50/50 and the photon is changed |
| Channel noise | Bit-flip channel: each photon is turned 90° with probability p. No loss, no dark counts, no multi-photon pulses |
| Eve | Intercept-resend on a chosen fraction f of photons, with a random ➕/✖️ filter; she resends the state she measured. In E91 she measures the pair at 0° or 45° |
| Public channel | Assumed authenticated. Only bases, check bits and relay XORs are announced |
| Check sample | 50 % of the sifted bits are revealed to estimate the QBER, then discarded |
| Abort rule | QBER > 11 % (BB84, B92, every relay link); CHSH S ≤ 2 (E91) |
| Post-processing | Cascade-style BINARY error correction + random-matrix privacy amplification (§7), used in the network demo |
| Not simulated | Finite-key security bounds, authentication of the public channel, other attacks (photon-number splitting, collective attacks) |
| Randomness | NumPy PCG64 stands in for quantum randomness |

**Separating noise from eavesdropping.** The QBER counts errors but cannot say who caused them. The study therefore measures them separately: sweeps over noise with Eve off, and sweeps over Eve with the noise off, plus the combined curves. §8 adds an automatic diagnosis: each link is calibrated, and a binomial test flags errors that its usual noise can't explain.

---

## 1. BB84 on an ideal channel

**Objective:** show basis choice, measurement, sifting and the agreed key.
**Method:** Alice sends n photons, each with a random bit and a random basis. Bob measures each in a random basis. They announce the bases and keep only the matching positions. Half of the kept bits are compared in public.
**Evidence:** `results/bb84_sample_run.csv` (32 photons: bits, bases, photons, matches). App tab ① shows the same table live.

| Measure | Result (20,000 photons × 30 runs) | Theory |
|---|---|---|
| Kept after sifting | 49.99 % | 50 % |
| QBER | 0.000 | 0 |
| Alice key = Bob key | yes, in every run | yes |

**Interpretation:** a wrong basis gives a random bit, so those positions are useless and are dropped. That's why only about half of the photons survive sifting.

## 2. BB84 with intercept-resend eavesdropping

**Method:** Eve taps a fraction f ∈ {0, 0.1, …, 1} of the photons, with no channel noise.
**Evidence:** `results/qber_vs_eve.csv`, `results/qber_study.png` (middle panel).

| Eve taps f | 0 | 0.2 | 0.4 | 0.5 | 0.8 | 1.0 |
|---|---|---|---|---|---|---|
| QBER (mean ± std, 30 runs) | 0.000 | 0.051 ± 0.005 | 0.100 ± 0.007 | 0.126 ± 0.006 | 0.200 ± 0.007 | 0.247 ± 0.009 |
| Runs aborted | 0 % | 0 % | 23 % | 100 % | 100 % | 100 % |

**Interpretation:** QBER = f/4. Eve picks the wrong filter half of the time; when she does, Bob's bit is wrong half of the time. ½ × ½ = ¼. Tapping every photon gives 25 %, which is far above the 11 % limit. To stay under the limit, Eve must tap fewer than about 44 % of the photons, and then she learns only part of the key. The real protocol removes that partial knowledge with privacy amplification, which is not simulated here.

## 3. Channel-noise / QBER study

**Method:** flip probability p from 0 to 0.20, with and without Eve, for BB84, B92 and E91.
**Evidence:** `results/qber_vs_noise.csv`, `results/qber_study.png` (left panel).

| p | BB84 | BB84 + Eve | B92 | E91 |
|---|---|---|---|---|
| 0.00 | 0.000 | 0.249 | 0.000 | 0.000 |
| 0.10 | 0.100 | 0.30 | 0.17 | 0.10 |
| 0.20 | 0.199 | 0.35 | 0.29 | 0.20 |

**Interpretation:**
- **BB84 and E91:** QBER = p. The key survives while p < 11 %.
- **Eve on top of noise:** adds about 25 % at low noise; at higher noise the curve rises as roughly p + 0.25 − p/2, because some of Eve's errors and noise errors cancel.
- **B92 is more sensitive to noise:** flipped photons create extra false "conclusive" clicks, so B92 crosses 11 % at p ≈ 0.06.
- **Key agreement:** every error is a key bit that differs between Alice and Bob. Without error correction, even 1 % noise corrupts the message (see §6).

## 4. Secondary protocols: B92 and E91

**B92.** Two non-orthogonal states: `|` = 0, `/` = 1. Bob keeps a bit only when his result is impossible for one of the two states (a conclusive click).

**E91.** Polarisation-entangled pairs |Φ+⟩.
- Alice measures at 0°, 22.5° or 45°; Bob at 22.5°, 45° or 67.5°.
- Equal angles give the key.
- The CHSH combination S = E(0, 22.5) − E(0, 67.5) + E(45, 22.5) + E(45, 67.5) checks for entanglement.

**Evidence:** `results/protocol_comparison.csv` (20,000 photons/pairs × 30 runs), `results/qber_study.png` (right panel).

| Protocol | Resource | Kept / sent | QBER no Eve | QBER Eve on all | Eve detected by |
|---|---|---|---|---|---|
| BB84 | 4 states, 2 bases | 50.0 % | 0.000 | 0.249 | QBER > 11 % (100 % of runs) |
| B92 | 2 states | 24.9 % | 0.000 | 0.333 | QBER > 11 % (100 % of runs) |
| E91 | entangled pairs | 22.2 % | 0.000 | 0.250 | CHSH **S = 2.82 ± 0.03 → 1.41 ± 0.05** (≤ 2 in 100 % of runs) |

**Interpretation:**
- **B92** is simpler (two states) but keeps half as many bits as BB84 and is more sensitive to noise.
- **E91** catches Eve without revealing key bits: the Bell test uses the non-key rounds. Measuring a pair destroys its entanglement, and S falls from the quantum value 2√2 ≈ 2.83 to √2 ≈ 1.41, below the classical bound of 2.
- **Cross-check:** the simulator's correlation E(a, b) = cos 2(a − b) matches PennyLane exactly for all 9 angle pairs (`test_e91_matches_pennylane`).

## 5. Quantum randomness (QRNG)

**Method:** prepare `/` (45°) and measure with the ➕ filter, which gives a 50/50 outcome. A tilt of the source (2°, 5° or 10°) models a biased device. Four checks are run on 100,000 bits: frequency (monobit), runs, chi-square on 4-bit blocks, and lag-1 serial correlation. A check passes when p ≥ 0.01.
**Evidence:** `results/qrng_tests.csv`.

| Source | Monobit p | Runs p | Chi-square p | Serial p | Verdict |
|---|---|---|---|---|---|
| Fair (0°) | 0.077 | 0.399 | 0.299 | 0.397 | all pass |
| 2° tilt | < 1e-4 | < 1e-4 | < 1e-4 | 0.50 | biased: caught |
| 10° tilt | < 1e-4 | < 1e-4 | < 1e-4 | 0.53 | biased: caught |

**Interpretation:** even a 2° misalignment (P(1) = 0.535) is detected. The serial test passes because the bits are still independent, only biased; this is why several checks are needed together. **Limit:** in a simulation the bits come from a pseudo-random generator. On hardware they would come from the photon measurement itself, and certification would need the full NIST SP 800-22 suite plus health tests.

## 6. Secure communication over a trusted-node network

**Scenario-agnostic:** in app tab ⑤ the sender, receiver, any number of relays, the message, the noise on each link and Eve's link are all inputs, so any given scenario can be entered on the spot.

**Method:**
1. Each link runs its own BB84.
2. Each relay announces *(key from the left) XOR (key to the right)* in public.
3. The receiver XORs every announcement into its own key, which recovers the sender's key.
4. The message is encrypted with a one-time pad: ciphertext = message XOR key.

**Evidence:** `results/relay_example.json` (Sender → Relay A → Relay B → Receiver).

| Case (noise 0 / 3 % / 0) | Link QBERs | Outcome |
|---|---|---|
| Raw sifted key, no correction | 0.000, 0.023, 0.000 | All links pass, but 1 key bit differs, so the receiver reads "QKD re**h**ay test message" |
| With error correction + privacy amplification | 0.000, 0.034, 0.000 | 0 key bits differ, and the message arrives exactly |
| Eve on link 2 | 0.000, **0.258**, 0.000 | Link 2 aborts, and **the message is not sent** |

**Interpretation and assumptions:**
- **The relays see every key, so they must be trusted** (physically secure and honest). The public XOR announcements reveal nothing on their own, because they are one-time-padded.
- One noisy link is enough to corrupt the message unless the keys are first corrected (§7).

## 7. Error correction and privacy amplification

**Method.**
- **Error correction:**
  1. Both sides shuffle the key with the same public permutation and split it into blocks of size 0.73/QBER.
  2. They compare block parities in public and binary-search each mismatched block to find and flip one wrong bit.
  3. Four passes run with doubling block size, then shuffled clean-up passes until two in a row find nothing.
  4. A 32-bit random-parity check verifies that the keys match.
- **Privacy amplification:** multiply the key by a public random binary matrix (universal hashing). The final length is raw × (1 − h(QBER)) − leaked parity bits − 16.

**Evidence:** `results/error_correction.csv` (8,000 photons × 30 runs per noise level).

| Noise p | 0 | 1 % | 3 % | 5 % | 6 % | 7 % | 8 % |
|---|---|---|---|---|---|---|---|
| Keys identical after correction | 100 % | 100 % | 100 % | 100 % | 100 % | 37 % | 0 % |
| Parity bits leaked / raw key | 0.04 | 0.13 | 0.31 | 0.49 | 0.55 | 0.64 | 0.70 |
| Final secret key / raw key | 0.95 | 0.78 | 0.49 | 0.21 | 0.11 | 0.02 | 0 |

**Interpretation:** every parity announced leaks one bit, and Eve may hold partial information on the rest, so the key must shrink. This simple BINARY method leaks more than full Cascade or LDPC codes. It yields a secure key up to about 6 % QBER, whereas efficient codes reach the 11 % limit. Above 6 %, the app reports "too noisy to distil a secure key" and blocks the message.

---

## 8. Noise or spy? Attributing the errors

**Problem:** noise and intercept-resend both produce random errors in both bases, so the QBER number alone can't say who caused them.

**Method:** baseline calibration plus a statistical test (`qkd.calibrate`, `qkd.diagnose`).
1. Calibrate each link once with no attacker: 100,000 photons give its normal QBER, the baseline b.
2. For each run, compute p = P(at least k errors in m checked bits | Binomial(m, b)), a one-sided binomial test.
3. If p < 0.01, the link is flagged as a **suspected eavesdropper**. Her tapping fraction is estimated as f ≈ 4·(QBER − b)/(1 − 2b), because intercept-resend on a fraction f adds f/4·(1 − 2b) to the QBER.
4. If p ≥ 0.01 but the QBER is above 11 %, the cause is **channel too noisy** (a damaged or overly long wire).
5. Otherwise, it's **normal channel noise**.

In the network demo, a link with a suspected spy is blocked **even when its QBER is under 11 %**.

**Evidence:** `results/noise_or_spy.csv` (4,000 photons, 100 runs per point).

| Wire's usual noise | Eve taps f | Flagged by baseline test | Caught by 11 % rule alone | Mean estimate of f |
|---|---|---|---|---|
| 0 % | 0 | 0 % (false alarms) | 0 % | – |
| 0 % | 0.05 | 100 % | 0 % | 0.05 |
| 3 % | 0 | 0 % (false alarms) | 0 % | – |
| 3 % | 0.10 | 90 % | 0 % | 0.10 |
| 3 % | 0.20 | 100 % | 0 % | 0.20 |
| 3 % | 0.30 | 100 % | 12 % | 0.30 |
| 8 % | 0 | 1 % (false alarms) | 0 % | – |
| 8 % | 0.10 | 48 % | 16 % | 0.14 |
| 8 % | 0.20 | 97 % | 88 % | 0.20 |

**Interpretation:**
- **Earlier detection:** the baseline test catches a 10 % tap on a 3 % wire 90 % of the time; the 11 % rule alone never does. False alarms stay at the chosen 1 % level.
- **Noisier wires hide small attacks better:** the 0.10 tap is caught only 48 % of the time on an 8 % wire.
- **The estimate of how much Eve tapped is accurate** to within about 0.01 once she is detected.
- **Limit:** a sudden new fault that makes the fibre noisier than its calibration also exceeds the baseline and is flagged the same way. The QBER alone can't tell a new fault from a spy, so the response is the same either way: stop, inspect the link, and recalibrate.

## Limitations

1. The photons are ideal: no loss, no detector inefficiency, no multi-photon pulses, so photon-number-splitting attacks can't be shown.
2. Only intercept-resend attacks are modelled.
3. The error correction is a simple BINARY/Cascade-style scheme, not full Cascade with backtracking, so it works only up to about 6 % QBER. Privacy amplification uses the asymptotic bound; there is no finite-key analysis. Tabs ①–④ show the raw sifted key.
4. The 11 % threshold is the standard asymptotic BB84 figure. It is applied to B92 for simplicity; real B92 thresholds are lower.
5. The randomness is pseudo-random (the simulation); the QRNG checks are basic, not a certification.

## Conclusion

- Mismatched bases make about 50 % of BB84 photons useless, which is why sifting is needed.
- Intercept-resend shows up statistically as QBER = f/4, so tapping every photon raises the QBER to 25 %.
- Channel noise adds QBER ≈ p, so a baseline is needed to tell noise from Eve.
- E91 detects Eve through the Bell test: S falls from 2.83 to 1.41.
- The agreed key can feed a one-time-pad cipher across a chain of trusted relays, and any link that fails its check blocks the message.
