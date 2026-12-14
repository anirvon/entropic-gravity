# Entropic Gravity

This Python simulation starts with a straight chain of nine unit links. At each step, each link turns independently by an angle drawn uniformly from −45° to +45°.

**Each animation saves a [video](demo/reference-frames.mp4) and a [radius plot](demo/radius_evolution.png).**
The plot shows the radius of the minimum enclosing circle against frame number, with **exponential and inverse decay fits**.

**[10,000-chain check](#check-the-result-across-10000-chains)** · At frame 100, the root mean square (RMS) distance between the ends was **2.981 link lengths**. The theoretical value is **3.000** to three decimal places.

[Quick start](#quick-start) · [Examples](#choose-a-simulation) · [Options](#command-line-options) · [Setup](#setup) · [Output files](#find-the-results) · [Radius plot](#read-the-radius-plot)

## Quick start

Run the simulation from the project directory with Python 3.10 or later. If you need the code or Python packages, see [Setup](#setup).

```bash
python3 entropic_string.py
```

The default run keeps the first point at the origin. It saves **`entropic_string_evolution.mp4`** and **`radius_evolution.png`** in the current directory.

**Run both views side by side** with the same sequence of turns as the [comparison video](demo/reference-frames.mp4).

```bash
python3 entropic_string.py --view both --seed 42 --output-dir runs/both
```

Open the video and the fitted radius plot in `runs/both/`. The script saves the files without opening a window.

## Choose a simulation

| What you want to see | Command |
| --- | --- |
| A new random run with the first point at the origin | `python3 entropic_string.py` |
| The fixed-end view with seed 42 | `python3 entropic_string.py --view fixed-end --seed 42 --output-dir runs/fixed-end` |
| Both ends moving around the center of mass | `python3 entropic_string.py --view center-of-mass --seed 42 --output-dir runs/center-of-mass` |
| Both views of the same chain in one video | `python3 entropic_string.py --view both --seed 42 --output-dir runs/both` |
| [Statistics for 10,000 chains](#check-the-result-across-10000-chains) | `python3 entropic_string.py --check` |

Use seed 42 to compare the same turns in all three views. The original [fixed-end demo](demo/chain.mp4) uses a different sequence.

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

## Setup

If you need a copy of the project, run these commands on Linux or WSL.

```bash
git clone https://github.com/anirvon/entropic-gravity.git
cd entropic-gravity
```

If your Python environment already has the [required packages](requirements.txt), go straight to the [quick start](#quick-start).
PyAV needs an H.264 encoder to create the video.

To install missing packages in an existing Python environment that you manage, run this command.

```bash
python3 -m pip install -r requirements.txt
```

### Optional virtual environment

To keep the project packages separate, use these commands instead. Create the environment and install the packages once.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

If you use this environment, run `source .venv/bin/activate` from the project directory in each new terminal.
Run `deactivate` to leave the environment.

## Find the results

**Use a separate output directory for each run you want to keep.** A new animation replaces the following files in its output directory.

| File | Contents |
| --- | --- |
| `entropic_string_evolution.mp4` | A 10.1-second H.264 video at 1600 × 900 pixels and 10 frames per second |
| `radius_evolution.png` | One [radius plot with both fits](#read-the-radius-plot) for the chain, even when both views are visible |
| `frames/frame_0000.png` through `frames/frame_0100.png` | The initial chain and 100 successive steps |

## Read the radius plot

The [side-by-side video](demo/reference-frames.mp4) and this plot use seed 42. The dashed circle is the smallest circle that contains all ten points.
Each point has the same mass. The black plus sign marks the center of mass.
The [fixed-end view](demo/chain.mp4) keeps the first point at the origin. The [center-of-mass view](demo/center-of-mass.mp4) keeps the black plus sign at the origin.
Both panels of the comparison show the same chain and give the same radius at every frame.

![Radius of the minimum enclosing circle versus frame number for seed 42, with exponential and inverse decay fits](demo/radius_evolution.png)

The blue points show the radius in link lengths. For frame number $n$, the red curve shows the exponential fit $a e^{-bn}+c$ and the green curve shows the inverse fit $a/(n+b)+c$.
Each curve has three fitted parameters and $101-3=98$ nominal degrees of freedom.
The frames are correlated and the simulation supplies no covariance matrix, so a statistical $\chi^2/\mathrm{NDF}$ is unavailable.

## Check the result across 10,000 chains

Run the check to reproduce the two simulation columns with seed 42. It prints the results without creating files.

```bash
python3 entropic_string.py --check
```

All distances are in link lengths. The radius uses all ten points. The RMS distance uses only the two ends.

| Frame | Mean circle radius | RMS end-to-end distance (simulation) | RMS end-to-end distance (theory) |
| ---: | ---: | ---: | ---: |
| 0 | 4.500 | 9.000 | 9.000 |
| 5 | 2.927 | 5.850 | 5.847 |
| 10 | 2.229 | 4.213 | 4.221 |
| 25 | 1.832 | 3.050 | 3.062 |
| 50 | 1.810 | 2.974 | 3.000 |
| **100** | **1.811** | **2.981** | **3.000** |

The [numerical test](test/test_entropic_string.py) calculates the expected value at each listed frame. For nine independent, uniformly oriented unit links, the limiting RMS distance is $\sqrt{9}=3$.
To use a different sample, run `python3 entropic_string.py --check --seed 7`.

## Run the tests

```bash
python3 -m unittest discover -s test -v
```

## How the chain illustrates entropic gravity

The simulation uses the polymer example from [Section 2 and Figure 1 of Erik Verlinde’s *On the Origin of Gravity and the Laws of Newton*](https://arxiv.org/pdf/1001.0785#page=4).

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
