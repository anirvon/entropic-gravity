#!/usr/bin/env python3
"""Animate the motion of a stretched chain and plot its enclosing radius."""

import argparse
import secrets
from pathlib import Path

import av
import cv2
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import Circle
from scipy.optimize import curve_fit

N_LINKS = 9
STEPS = 100
MAX_TURN = np.pi / 4
VIEW_TITLES = {"fixed-end": "First point at the origin", "center-of-mass": "Center of mass at the origin"}


def simulate_chains(rng, n_chains=1, steps=STEPS):
    """Yield the straight chains and then the positions after each turn."""
    angles = np.zeros((n_chains, N_LINKS))
    for frame in range(steps + 1):
        if frame:
            angles += rng.uniform(-MAX_TURN, MAX_TURN, size=angles.shape)

        # Each angle gives the direction of a link relative to the x-axis.
        points = np.zeros((n_chains, N_LINKS + 1, 2))
        points[:, 1:, 0] = np.cumsum(np.cos(angles), axis=1)
        points[:, 1:, 1] = np.cumsum(np.sin(angles), axis=1)
        yield points


def enclosing_circle(points):
    """Return the center and radius of the smallest circle that contains one chain."""
    return cv2.minEnclosingCircle(points.astype(np.float32))


def sample_chain_sizes(rng):
    """Yield the mean radius and the squared end-to-end distances for 10,000 chains."""
    for frame, points in enumerate(simulate_chains(rng, n_chains=10_000)):
        if frame in (0, 5, 10, 25, 50, 100):
            radii = [enclosing_circle(chain)[1] for chain in points]
            distances_squared = np.sum(points[:, -1] ** 2, axis=1)
            yield frame, np.mean(radii), distances_squared


def plot_frame(axes, points, frame_idx, views):
    """Draw the same chain in each reference frame. Return its enclosing radius."""
    # Each point has the same mass. Translate the circle with the chain.
    mass_center = points.mean(axis=0)
    center, radius = enclosing_circle(points)
    caption = f"Frame {frame_idx}, Radius of Min Enclosing Circle: {radius:.2f}"
    show_center = "center-of-mass" in views
    limit = N_LINKS + 1
    for ax, view in zip(axes, views, strict=True):
        origin = mass_center if view == "center-of-mass" else points[0]
        positions = points - origin
        ax.clear()
        ax.plot(positions[:, 0], positions[:, 1], '-o')
        ax.add_patch(Circle(center - origin, radius, color='blue', fill=False, linestyle='--', linewidth=1.5, alpha=0.5))
        ax.set_xlim(-limit, limit)
        ax.set_ylim(-limit, limit)
        ax.set_aspect('equal', adjustable='box')
        ax.set_title(VIEW_TITLES[view] if show_center else caption)
        if show_center:
            x, y = mass_center - origin
            ax.plot(x, y, 'k+', markersize=12, markeredgewidth=2, label="Center of mass")

    if show_center:
        fig = axes[0].figure
        fig.suptitle(caption)
        if not fig.legends:
            fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 0.02))
    return radius


def render_animation(rng, output_dir, steps=STEPS, view="fixed-end"):
    """Save each frame as a PNG and encode the same pixels in the video."""
    frame_dir = output_dir / "frames"
    frame_dir.mkdir(parents=True, exist_ok=True)
    fig = Figure(figsize=(16, 9), dpi=100)
    canvas = FigureCanvasAgg(fig)
    views = tuple(VIEW_TITLES) if view == "both" else (view,)
    axes = fig.subplots(ncols=len(views), squeeze=False)[0]
    if view == "both":
        fig.subplots_adjust(left=0.045, right=0.975, wspace=0.15)
    radii = []

    with av.open(str(output_dir / "entropic_string_evolution.mp4"), mode="w") as video:
        stream = video.add_stream("h264", rate=10)
        stream.width, stream.height = canvas.get_width_height()
        stream.pix_fmt = "yuv420p"

        for index, chains in enumerate(simulate_chains(rng, steps=steps)):
            radii.append(plot_frame(axes, chains[0], index, views))
            canvas.print_png(frame_dir / f"frame_{index:04d}.png")
            frame = av.VideoFrame.from_ndarray(np.asarray(canvas.buffer_rgba()), format="rgba")
            for packet in stream.encode(frame):
                video.mux(packet)
            print(f"Processing frame {index}/{steps}", end="\r", flush=True)

        for packet in stream.encode():
            video.mux(packet)

    print()
    return np.asarray(radii)


def exp_decay(x, a, b, c):
    return a * np.exp(-b * x) + c


def inverse_decay(x, a, b, c):
    return a / (x + b) + c


def plot_radius_evolution(radii):
    """Plot the measured radii and two unweighted decay curves."""
    fig = Figure(figsize=(16, 9), dpi=100)
    ax = fig.subplots()
    frames = np.arange(len(radii))
    ax.plot(frames, radii, '-o', label='Measured Radii')

    models = (
        (exp_decay, "Exponential", "r--", [2.5, 0.1, 2]),
        (inverse_decay, "Inverse", "g--", [1, 1, 1]),
    )
    for model, name, style, guess in models:
        # A positive b keeps the inverse curve finite at every frame, including frame zero.
        try:
            params, _ = curve_fit(model, frames, radii, p0=guess, bounds=([0, np.finfo(float).eps, 0], np.inf))
        except RuntimeError as error:
            print(f"{name} fit did not converge: {error}")
            continue
        a, b, c = params
        ax.plot(frames, model(frames, *params), style, label=f'{name} Decay Fit: a={a:.2f}, b={b:.2f}, c={c:.2f}')

    ax.set_xlabel('Frame')
    ax.set_ylabel('Radius of Min Enclosing Circle')
    ax.set_title('Evolution of Min Enclosing Circle Radius')
    ax.legend()
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, help="Use a nonnegative integer to repeat a run.")
    parser.add_argument("--view", choices=(*VIEW_TITLES, "both"), help="Choose the origin or compare both views. The default is fixed-end.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Print statistics for 10,000 chains. The default seed is 42.")
    mode.add_argument("--output-dir", type=Path, default=Path("."), help="Save the frames, video and plot in this directory.")
    args = parser.parse_args()
    if args.check and args.view:
        parser.error("--view applies only to the animation")
    seed = args.seed
    if seed is None:
        seed = 42 if args.check else secrets.randbits(32)
    if seed < 0:
        parser.error("--seed must be nonnegative")

    rng = np.random.default_rng(seed)
    if args.check:
        print("Frame    Mean circle radius    RMS end-to-end distance")
        for frame, mean_radius, distances_squared in sample_chain_sizes(rng):
            rms_distance = np.sqrt(np.mean(distances_squared))
            print(f"{frame:5d}    {mean_radius:18.3f}    {rms_distance:23.3f}")
        return

    print(f"Random seed: {seed}")
    radii = render_animation(rng, args.output_dir, view=args.view or "fixed-end")
    output_dir = args.output_dir.resolve()
    plot_radius_evolution(radii).savefig(output_dir / "radius_evolution.png")
    print(f"Saved the video to {output_dir / 'entropic_string_evolution.mp4'}")
    print(f"Saved the radius plot to {output_dir / 'radius_evolution.png'}")
    print(f"Saved the frames in {output_dir / 'frames'}")
    print("The fits show trends only. Chi-squared/NDF is undefined because the frames are correlated and no covariance matrix is available.")


if __name__ == "__main__":
    main()
