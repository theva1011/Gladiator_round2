# QKD Lab: quantum key distribution, step by step

An interactive **simulation** of how two parties make a secret key with quantum physics, how an eavesdropper gets caught, and how the key then protects a real message.
Quantum-Learn-A-Thon, final round.

**Live app:** https://gladiatorround2-5p8unner4icvf3stvurc8v.streamlit.app/

> **Simulation, not hardware.** Photons, filters, noise and the attacker are modelled in NumPy using the Born rule. See [REPORT.md](REPORT.md) for every assumption.

## What it covers

| Tab | Protocol / topic | What you can do |
|---|---|---|
| Start here | The context, from zero | A scroll-driven 3-D story (three.js) with two hands-on scenes, then short sections on secret messages, keys, photons, filters, Alice/Bob/Eve, every short form, and the tools used. Each chapter starts with an *In plain words* box and ends with a button that moves on to the next chapter |
| BB84 | Prepare → measure → compare bases → sift → QBER → key | See every photon: Alice's bit and basis, Eve's filter, noise flips, Bob's basis and result, kept/checked/dropped |
| QBER study | Channel noise vs intercept-resend Eve | A **noise-or-spy diagnosis** (calibrated baseline plus a binomial test); optional graphs: QBER curves over repeated runs with error bars, the 11 % abort line, CSV download and a detection-power chart |
| B92 & E91 | Two-state protocol; entangled pairs with a CHSH Bell test | Kept-bit rate, QBER, S = 2.83 (quantum) vs ≤ 2 (Eve), comparison with BB84 |
| Secure network | Trusted-node relay + error correction + privacy amplification + one-time-pad encryption | **Any scenario**: type the sender, receiver, relays and message, set noise per link, and put Eve on any link. Quick-scenario buttons, and a scroll-driven 3-D story of the run |
| Randomness (QRNG) | Quantum random bits | Monobit, runs, chi-square and serial-correlation checks; a tilted source shows the checks catching bias |
| Record | Assumptions, simulator versions, run record | Download the current parameters and results as JSON |

**Using a scenario given on the spot:** open the **Secure network** chapter. Type the scenario's sender and receiver, list the relays in between (comma separated) and type the message. Then set each link's noise and choose where the attacker sits. The app replays the run as a 3-D scroll story (photons, QBER per link, key forwarding) and either delivers or blocks the message.

## Run it

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Reproduce the results and checks

```bash
python test_qkd.py     # 10 reference tests (ideal BB84, Eve = 25 %, noise = p, B92 = 25 % kept,
                       # E91 S = 2.83 -> 1.41, PennyLane cross-check, QRNG bias caught, relay + OTP,
                       # error correction + privacy amplification, noise-or-spy diagnosis)
python run_study.py    # writes results/*.csv, results/*.json and results/qber_study.png
```

`test_e91_matches_pennylane` also needs `pip install pennylane`; it's skipped if PennyLane is missing.

## Files

| File | Purpose |
|---|---|
| `qkd.py` | The simulator: `bb84`, `b92`, `e91`, `qrng`, `randomness_tests`, `calibrate`, `diagnose`, `reconcile`, `privacy_amplification`, `distil`, `relay_network`, `otp`, `qber_sweep` |
| `streamlit_app.py` | The interactive app |
| `test_qkd.py` | Reference test cases |
| `run_study.py` | The repeated-run study behind every number in the report |
| `results/` | Raw results, configuration and figures |
| `REPORT.md` | Technical report: one section per protocol, with assumptions, results, limitations and conclusion |

## Key results (30 repeated runs each)

- **BB84:** 50.0 % of photons survive sifting. QBER is 0 without Eve and **24.9 %** with intercept-resend on every photon.
- **QBER = f/4** when Eve taps a fraction f; she's detected in 100 % of runs once f ≥ 0.5.
- **Noise:** QBER ≈ p for BB84 and E91; B92 crosses the 11 % limit already at p ≈ 0.06.
- **E91:** CHSH **S = 2.82 ± 0.03** with no Eve and **1.41 ± 0.05** with Eve, below the classical bound of 2.
- **QRNG:** a fair source passes all four checks; a 2° source tilt fails three of them.
- **Relay:** Eve on any link pushes that link's QBER to about 26 %, so the message is blocked.
- **Noise or spy:** a calibrated baseline plus a binomial test catches a 10 % tap on a 3 % noisy wire in 90 % of runs (the 11 % rule alone: 0 %), with about 1 % false alarms, and estimates how much Eve tapped.
- **Error correction + privacy amplification:** with 3 % noise the raw key garbles the message, while the corrected key delivers it exactly. A secure key is distilled up to about 6 % QBER.
