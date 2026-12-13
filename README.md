# Entropic Gravity

Why do the ends of a stretched chain tend to move closer together when each link turns at random?

[Watch the 10-second example](demo/chain.mp4)

The animation shows a two-dimensional version of the polymer example in [Section 2 and Figure 1 of Erik Verlinde's paper on entropic gravity](https://arxiv.org/pdf/1001.0785#page=4).

The chain starts with ten points in a straight line. The first point stays at the origin. Each of the nine links has length 1.
At each step, each link turns independently by an angle drawn uniformly from −45° to +45°.
No instruction tells the free end to move toward the origin.

**Watch the dashed circle.** It is the smallest circle that contains all ten points. Its radius can increase for several steps.
Over many runs, the average radius decreases from its initial value. The total length of the chain stays at 9.

## How the chain illustrates entropic gravity

To reach the full length of the chain, all nine links must point in the same direction.
Many different arrangements put the free end closer to the fixed end.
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

## Run the simulation

Use Python 3.10 or later. PyAV needs an H.264 encoder.
On Linux or WSL, run these commands from the project directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 entropic_string.py
```

The script saves the initial state and 100 steps in `frames/`.
It writes a video at 10 frames per second to `entropic_string_evolution.mp4`.
It saves the radius plot as `radius_evolution.png`.
Each run replaces these files in the output directory. The example in `demo/` stays unchanged.

Each run uses a new sequence of angles. The two curves on the radius plot show possible trends for one run.
