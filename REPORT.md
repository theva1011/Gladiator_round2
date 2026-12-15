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
| Not simulated | Error correction, privacy amplification, finite-key security bounds, other attacks (photon-number splitting, collective attacks) |
| Randomness | NumPy PCG64 stands in for quantum randomness |

**Separating noise from eavesdropping.** The QBER counts errors but cannot say who caused them. The study therefore measures them separately: sweeps over noise with Eve off, and sweeps over Eve with the noise off, plus the combined curves. In practice, the channel's own QBER is calibrated first, and any rise above that baseline is treated as an attack.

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

| Case | Link QBERs | Outcome |
|---|---|---|
| Clean (noise 0 / 1 % / 0) | 0.000, 0.008, 0.000 | All links pass. 1 key bit differs, so 1 character is garbled |
| Eve on link 2 | 0.000, **0.288**, 0.000 | Link 2 aborts, and **the message is not sent** |

**Interpretation and assumptions:**
- **The relays see every key, so they must be trusted** (physically secure and honest). The public XOR announcements reveal nothing on their own, because they are one-time-padded.
- One noisy link is enough to corrupt the message. That's why real systems add error correction and privacy amplification before using the key.

---

## Limitations

1. The photons are ideal: no loss, no detector inefficiency, no multi-photon pulses, so photon-number-splitting attacks can't be shown.
2. Only intercept-resend attacks are modelled.
3. There is no error correction, privacy amplification or finite-key analysis. The "key" is the raw sifted key.
4. The 11 % threshold is the standard asymptotic BB84 figure. It is applied to B92 for simplicity; real B92 thresholds are lower.
5. The randomness is pseudo-random (the simulation); the QRNG checks are basic, not a certification.

## Conclusion

- Mismatched bases make about 50 % of BB84 photons useless, which is why sifting is needed.
- Intercept-resend shows up statistically as QBER = f/4, so tapping every photon raises the QBER to 25 %.
- Channel noise adds QBER ≈ p, so a baseline is needed to tell noise from Eve.
- E91 detects Eve through the Bell test: S falls from 2.83 to 1.41.
- The agreed key can feed a one-time-pad cipher across a chain of trusted relays, and any link that fails its check blocks the message.
