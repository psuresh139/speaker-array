# Mid-air touch with a speaker array

A board of 256 small ultrasonic speakers can push on your fingertips through the air. All play one 40 kHz tone, and the only choice is when in the cycle each one starts. **Which choice pushes hardest on three fingertips at once, and can it keep up with a moving hand?**

This is a short study, in simulation only. No hardware was built and nothing was measured on skin.

## The idea in one picture

![Start times on the board, the arrows they add up to at each finger, and the resulting push](figures/explainer.gif)

The function being chosen is a list of 256 start times, one per speaker. Each speaker's wave reaches a finger as a small arrow: its length is how loud it arrives, its direction is when. The arrows add end to end, and the push is the square of the total length. Choosing well means lining the arrows up at three places at once, and doing it again every time the hand moves. ([Source of the animation](figures/make_explainer.py).)

![A moving hand: aiming where it was, against predicting where it will be](figures/moving_hand.gif)

*Top view at fingertip height, slowed ten times. Circles are the fingers. Left aims where they were; right predicts.*

## What we found

1. **Choosing the pattern is the easy part.** For two and three fingers, the best pattern found is within 0.07% of a proven upper limit, and most of that gap comes from the grid used to compute the limit. The obvious shortcut (add the one-finger patterns) falls short by a median 32% on random three-finger hand positions.
2. **Aiming is the hard part.** A fingertip that moves about 4 mm loses half the push. Computing a new pattern takes under 1 ms on one CPU core; the assumed camera delay is 15 ms.
3. **Prediction helps, but the choice of predictor matters little.** On 544 recorded reaches shrunk to fit over the board, the full system delivers 0.62 to 0.70 of an ideal instant response with a small neural network or a straight-line guess, against 0.95 if the future were known. At full speed the network predicts position better than the classical filters (6.9 mm error 40 ms ahead, against 7.6 mm for Kalman).
4. **Tracker noise decides what is worth buying.** A 240 Hz camera adds about 0.2 if its noise is independent from frame to frame, and almost nothing if the noise drifts.

![Two fingertips: each method against the upper limit](figures/two_finger_ceiling.png)

![The full loop, step by step](figures/end_to_end.png)

## Notebooks, in order

| Notebook | Question |
|---|---|
| [01 Two fingertips](notebooks/01_two_fingers.ipynb) | How close do practical methods get to the best possible? |
| [02 Three fingertips](notebooks/02_three_fingers.ipynb) | Do the shortcuts survive a third point? |
| [03 A moving hand](notebooks/03_moving_hand.ipynb) | What is lost between seeing the hand and playing the pattern? |
| [04 A fast loop](notebooks/04_fast_loop.ipynb) | Do speaker response time, prediction or learning change the picture? |
| [05 Real reaches](notebooks/05_real_reaches.ipynb) | Do the predictors hold up on recorded human motion? |

Each notebook asks you to guess before it answers and ends with a few exercises. [RESEARCH.md](RESEARCH.md) lists the sources.

## Limits

- Speakers are ideal points with a simple response-time model taken from the literature. Real parts have directivity, spread and crosstalk.
- Tracker noise is simulated (1 mm). This is the largest unknown.
- The recorded reaches follow one point on the hand, not a fingertip.
- The pressure score says nothing about what a finger actually feels.

## Where this stops, and what would come next

The study is closed as a first pass. In order of value, a second pass would:

1. record a real hand tracker on a still and a moving fingertip, to get its noise;
2. measure how one transducer responds to a sudden phase change;
3. predict uncertainty along with position, and mute rather than push in the wrong place;
4. add speaker directivity, and compare with the published [GS-PAT](https://discovery.ucl.ac.uk/id/eprint/10106840/) solver.

## Run

Needs Python with `numpy`, `torch`, `matplotlib`, `jupyter` and `nbformat`. Notebooks 01, 02, 04 and 05 expect a CUDA GPU (developed on an RTX 3060, 12 GB). Run each from the `notebooks/` folder; notebook 05 reads notebook 04 and downloads 12 MB of recordings into `notebooks/data/`. The film in notebook 03 needs `ffmpeg`.

```sh
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 01_two_fingers.ipynb
```

## License

[MIT](LICENSE) for the code and text here. The adapted golden-section routine and the recorded reaches keep their own CC BY 4.0 terms, credited below.

## Credits

- The golden-section search is adapted from K. Mandli, [*intro-numerical-methods*](https://github.com/mandli/intro-numerical-methods) (Columbia APMA 4300), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Recorded reaches: Z. Zhang and J. Hong, [*Dataset of Human Hand Motion Planning*](https://zenodo.org/records/11237258), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data are downloaded by the notebook and not redistributed here.
