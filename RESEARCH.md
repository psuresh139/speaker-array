# Low-latency pathways

Notes behind `notebooks/04_fast_loop.ipynb` and `05_real_reaches.ipynb` (2026-12-27). Sources marked *summary* were read only as search summaries, not in full.

| Pathway | Status | Source |
|---|---|---|
| Model speaker response time | done: first-order, τ swept | [gradual phase shift, IEEE ToH 2020](https://doi.org/10.1109/toh.2020.2965946) (summary: τ ≈ 0.23 ms, Q ≈ 29, ~1 ms recovery, stepped phase changes) |
| Smooth phase changes in hardware | open | [AUTD3 silencer](https://shinolab.github.io/autd3-doc/en/Users_Manual/API/silencer.html) (summary) |
| Re-aim faster than the tracker | done: 1 kHz loop, carried dials | this project |
| Filters for prediction | done: straight line, Kalman, 1€ | [1€ filter](https://cristal.univ-lille.fr/~casiez/1euro) (summary) |
| Learned predictor | trained on invented motion, tested on recorded reaches | [Zhang & Hong reaches](https://zenodo.org/records/11237258) (one hand point, not a fingertip) |
| Learned phase solver | tried, not worth it at three points | [acoustic hologram network](https://pmc.ncbi.nlm.nih.gov/articles/PMC10300756/) (summary) |
| Higher-rate sensing | open: value depends on noise spectrum | [EventHands, 1 kHz event camera](https://arxiv.org/abs/2012.06475) (summary; hand pose, not evaluated here) |
| Existing fast solver to compare | open | [GS-PAT](https://discovery.ucl.ac.uk/id/eprint/10106840/13/Hirayama_GS-PAT-%20High-Speed%20Multi-Point%20Sound-Fields%20for%20Phased%20Arrays%20of%20Transducers_AAM.pdf) |
| Compiled or FPGA re-aim | not needed while the camera dominates | |

## Next, in order

1. Record a real tracker's noise on a still and a moving fingertip. The camera conclusion depends on it.
2. Find or record fingertip trajectories labelled by person, then retrain holding out whole people.
3. Predict uncertainty as well as position, and decide when to mute rather than miss.
4. Measure one transducer's response to a phase jump.

No public raw data on hand tracker noise turned up in a short search.
