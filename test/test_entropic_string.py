import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import numpy as np
from matplotlib.figure import Figure

from entropic_string import enclosing_circle, plot_frame, plot_radius_evolution, render_animation, sample_chain_sizes, simulate_chains


class EntropicStringTest(unittest.TestCase):
    def test_initial_chain(self):
        frames = list(simulate_chains(np.random.default_rng(1), steps=2))
        self.assertEqual(len(frames), 3)
        self.assertEqual(frames[0].shape, (1, 10, 2))
        points = frames[0][0]
        np.testing.assert_array_equal(points[:, 0], np.arange(10))
        np.testing.assert_array_equal(points[:, 1], 0)
        center, radius = enclosing_circle(points)
        np.testing.assert_allclose(center, [4.5, 0])
        # OpenCV adds a small margin to the radius.
        self.assertAlmostEqual(radius, 4.5, delta=2e-4)

    def test_fixed_origin_and_unit_links(self):
        for chains in simulate_chains(np.random.default_rng(2), n_chains=8):
            np.testing.assert_array_equal(chains[:, 0], 0)
            links = np.diff(chains, axis=1)
            np.testing.assert_allclose(np.linalg.norm(links, axis=2), 1, rtol=1e-12)

    def test_same_seed_repeats_the_trajectory(self):
        first = list(simulate_chains(np.random.default_rng(3), steps=10))
        second = list(simulate_chains(np.random.default_rng(3), steps=10))
        np.testing.assert_array_equal(first, second)

    def test_center_of_mass_view_translates_the_chain_and_circle_together(self):
        axes = Figure().subplots(ncols=2)
        for frame, chains in enumerate(simulate_chains(np.random.default_rng(42), steps=3)):
            points = chains[0].copy()
            radius = plot_frame(axes, chains[0], frame, ("fixed-end", "center-of-mass"))
            fixed, centered = axes
            shifted = centered.lines[0].get_xydata()
            np.testing.assert_array_equal(chains[0], points)
            np.testing.assert_array_equal(fixed.lines[0].get_xydata(), points)
            np.testing.assert_allclose(shifted.mean(axis=0), 0, atol=1e-14)
            np.testing.assert_allclose(shifted - shifted[0], points, atol=1e-14)
            np.testing.assert_allclose(fixed.lines[1].get_xydata()[0], points.mean(axis=0))
            np.testing.assert_array_equal(centered.lines[1].get_xydata()[0], [0, 0])
            np.testing.assert_allclose(centered.patches[0].center, fixed.patches[0].center - points.mean(axis=0))
            self.assertEqual(centered.patches[0].radius, fixed.patches[0].radius)
            self.assertEqual(radius, enclosing_circle(points)[1])
        self.assertEqual(len(axes[0].figure.legends), 1)

    def test_mean_squared_end_to_end_distance(self):
        # A turn multiplies the mean x component by sin(angle)/angle.
        # Two independent links give the square of this component in their mean dot product.
        angle = np.pi / 4
        factor = np.sin(angle) / angle
        samples = list(sample_chain_sizes(np.random.default_rng(42)))
        self.assertEqual([frame for frame, _, _ in samples], [0, 5, 10, 25, 50, 100])
        for frame, _, distances_squared in samples:
            with self.subTest(frame=frame):
                self.assertEqual(len(distances_squared), 10_000)
                expected = 9 + 9 * 8 * factor ** (2 * frame)
                standard_error = distances_squared.std(ddof=1) / np.sqrt(len(distances_squared))
                self.assertAlmostEqual(distances_squared.mean(), expected, delta=5 * standard_error)

    def test_video_includes_the_initial_and_final_frames(self):
        with TemporaryDirectory() as directory:
            output = Path(directory)
            with redirect_stdout(StringIO()):
                radii = render_animation(np.random.default_rng(42), output, steps=2)

            self.assertEqual(len(radii), 3)
            frames = sorted(path.name for path in (output / "frames").glob("*.png"))
            self.assertEqual(frames, ["frame_0000.png", "frame_0001.png", "frame_0002.png"])
            with av.open(str(output / "entropic_string_evolution.mp4")) as video:
                stream = video.streams.video[0]
                self.assertEqual(stream.codec_context.name, "h264")
                self.assertEqual(stream.average_rate, 10)
                self.assertEqual([(frame.width, frame.height) for frame in video.decode(stream)], [(1600, 900)] * 3)

    def test_decay_curves_remain_finite_and_decrease(self):
        # Without bounds, the inverse curve for this seed had a pole between frames 1 and 2.
        chains = simulate_chains(np.random.default_rng(139))
        radii = [enclosing_circle(points[0])[1] for points in chains]
        figure = plot_radius_evolution(radii)
        lines = figure.axes[0].lines
        self.assertEqual(len(lines), 3)
        np.testing.assert_array_equal(lines[0].get_ydata(), radii)
        for line in lines[1:]:
            values = line.get_ydata()
            self.assertTrue(np.isfinite(values).all())
            self.assertTrue((np.diff(values) <= 0).all())
