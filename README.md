# Entropic Gravity

Watch a stretched chain coil as its links turn at random. Use the Python simulation to compare two reference frames or measure the size of 10,000 chains.

**Demo results** · [Side-by-side video](demo/reference-frames.mp4) · [Radius plot with both fits](demo/radius_evolution.png) · [Center-of-mass video](demo/center-of-mass.mp4) · [Fixed-end video](demo/chain.mp4)

**Run it yourself** · [Quick start](#quick-start) · [Examples](#choose-a-simulation) · [Options](#command-line-options) · [Output files](#find-the-results)

## Quick start

Use Python 3.10 or later on Linux or WSL. PyAV needs an H.264 encoder to create the video.
If you already have the repository, open its directory and skip the first two commands.

```bash
git clone https://github.com/anirvon/entropic-gravity.git
cd entropic-gravity
```

Set up the Python environment once.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

**Run both views side by side** with the same sequence of turns as the [comparison video](demo/reference-frames.mp4).

```bash
python3 entropic_string.py --view both --seed 42 --output-dir runs/both
```

The script saves two main results without opening a window.

- Open **`runs/both/entropic_string_evolution.mp4`** to watch the chain in both reference frames.
- Open **`runs/both/radius_evolution.png`** to see the radius of the minimum enclosing circle at each frame, with exponential and inverse decay fits.

In a new terminal, run `source .venv/bin/activate` from the project directory before you run the script.

## Choose a simulation

| What you want to see | Command |
| --- | --- |
| A new random run with the first point at the origin | `python3 entropic_string.py` |
| The fixed-end view with seed 42 | `python3 entropic_string.py --view fixed-end --seed 42 --output-dir runs/fixed-end` |
| Both ends moving around the center of mass | `python3 entropic_string.py --view center-of-mass --seed 42 --output-dir runs/center-of-mass` |
| Both views of the same chain in one video | `python3 entropic_string.py --view both --seed 42 --output-dir runs/both` |
| [Statistics for 10,000 chains](#check-the-result-across-10000-chains) | `python3 entropic_string.py --check` |

The three animation commands with seed 42 use the same turns. The original [fixed-end demo](demo/chain.mp4) uses a different sequence.

## Command-line options

Run `python3 entropic_string.py --help` to see these options in the terminal.

| Option | Effect | Default |
| --- | --- | --- |
| `--view` | Select `fixed-end`, `center-of-mass`, or `both`. | `fixed-end` |
| `--seed` | Supply a nonnegative integer to repeat a run. Each animation prints its seed. | A new seed for each animation, or `42` for `--check` |
| `--output-dir` | Select a directory for the video, frames, and plot. The script creates it if necessary. | Current directory |
| `--check` | Print six rows of statistics without creating images or a video. | Off |
| `-h`, `--help` | Show the options and exit. | Off |

You can use `--seed` with `--check`. The options `--view` and `--output-dir` apply only to animations.

## Find the results

**Use a separate output directory for each run you want to keep.** A new animation replaces the following files in its output directory.

| File | Contents |
| --- | --- |
| `entropic_string_evolution.mp4` | A 10.1-second H.264 video at 1600 × 900 pixels and 10 frames per second |
| `radius_evolution.png` | One [radius plot with both fits](#read-the-radius-plot) for the chain, even when both views are visible |
| `frames/frame_0000.png` through `frames/frame_0100.png` | The initial chain and 100 successive steps |

## What the animation shows

Why do the ends of a stretched chain tend to move closer together when each link turns at random?

The animation shows a two-dimensional version of the polymer example in [Section 2 and Figure 1 of Erik Verlinde's paper on entropic gravity](https://arxiv.org/pdf/1001.0785#page=4).

The chain starts with ten points in a straight line. Each of the nine links has length 1.
At each step, each link turns independently by an angle drawn uniformly from −45° to +45°.
No instruction tells the ends to move closer together.

**Watch the dashed circle.** It is the smallest circle that contains all ten points. Its radius can increase for several steps.
Over many runs, the average radius decreases from its initial value. The total length of the chain stays at 9.

### Compare the two reference frames

Both panels in the [comparison video](demo/reference-frames.mp4) show the same chain at the same scale.
The black plus sign marks the center of mass. Each of the ten points has the same mass.

- **Left** — The first point stays at the origin. The center of mass moves as the chain changes shape.
- **Right** — The center of mass stays at the origin. Both ends can move.

At each step, the program subtracts the mean position of the ten points from each position in the right panel.
It shifts the dashed circle by the same amount. The center of this circle can differ from the center of mass.
The change of origin preserves the shape, the distance between the ends and the circle radius.
The simulation does not calculate the motion of the whole chain through a fluid.

## How the chain illustrates entropic gravity

To reach the full length of the chain, all nine links must point in the same direction.
Many different arrangements put the two ends closer together.
Random turns give the chain access to these arrangements. The straight chain usually coils after release.

For an ideal polymer in a heat bath, let $x$ be the extension along the direction of stretch.
Let $\Omega(x)$ measure the number of configurations available at that extension.
If their energy is independent of the extension, the entropy and the mean restoring force obey

$$
S(x) = k_{\mathrm B}\ln\Omega(x), \qquad F_x = T\frac{\partial S}{\partial x}.
$$

Here $k_{\mathrm B}$ is Boltzmann's constant and $T$ is the absolute temperature.
Near full extension, a further increase in $x$ reduces the entropy. The force therefore points back toward smaller extensions.
The animation shows the statistical tendency behind this force. It measures the size of the chain. It does not measure the force.

In [Section 3 of the paper](https://arxiv.org/pdf/1001.0785#page=7), Verlinde proposes that a similar mechanism can produce gravitational attraction.
In his proposal, the entropy associated with a surface increases as a particle approaches it.
The inverse-square law requires additional assumptions about how the surface stores information and energy.
The dashed circle in this animation only measures the size of the chain.

## Read the radius plot

This plot comes from the [side-by-side video](demo/reference-frames.mp4) with seed 42. Both views give the same radius at every frame.
For example, the radius decreases from 4.14 link lengths at frame 24 to 1.00 at frame 35.

![Radius of the minimum enclosing circle versus frame number for seed 42, with exponential and inverse decay fits](demo/radius_evolution.png)

The blue points show the radius in units of one link length. Each dashed curve shows a possible trend for this run.
For frame number $n$, the red exponential fit is $a e^{-bn}+c$ and the green inverse fit is $a/(n+b)+c$.
The script fits $a$, $b$, and $c$ separately for each curve. It keeps $a$ and $c$ nonnegative and $b$ positive.

Each fit gives equal weight to all 101 radii. Three fitted parameters give $101-3=98$ nominal degrees of freedom.
Consecutive frames are correlated, and the simulation supplies no covariance matrix.
For this reason, the fits have no statistical $\chi^2/\mathrm{NDF}$ value.

## Check the result across 10,000 chains

Run this command to reproduce the table without creating images or a video.

```bash
python3 entropic_string.py --check
```

The check uses seed 42. To generate a different sample, run `python3 entropic_string.py --check --seed 7`.
The table summarizes 10,000 independent chains. A single animation can differ from the average even with the same seed.
All distances are in units of one link length.

| Frame | Mean radius of the enclosing circle | Root mean square distance between the ends |
| ---: | ---: | ---: |
| 0 | 4.500 | 9.000 |
| 5 | 2.927 | 5.850 |
| 10 | 2.229 | 4.213 |
| 25 | 1.832 | 3.050 |
| 50 | 1.810 | 2.974 |
| 100 | 1.811 | 2.981 |

The two columns measure different properties. The circle contains every point. The distance between the ends uses only the first and last points.
When the nine links have independent, uniformly distributed directions, the cross terms in the squared end-to-end distance average to zero.
Each unit link contributes 1 to the mean square distance. The expected root mean square distance is therefore $\sqrt{9}=3$.

## Run the tests

```bash
python3 -m unittest discover -s test -v
```

The tests check the fixed end, link lengths, initial circle, repeatability and the change of origin.
They also check the video and the decay curves. At each frame in the table, they compare the mean square distance between the ends with its theoretical value.
