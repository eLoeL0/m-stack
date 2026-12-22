import math
import unittest

from checks import check_bounds, check_count, check_sync


class BoundsTests(unittest.TestCase):
    def test_exact_safe_edges_pass(self):
        check_bounds(frame=0, label="title", bounds_px=[10, 20, 90, 80],
                     safe_rect_px=(10, 20, 90, 80))

    def test_clipping_fails_on_each_side(self):
        for bounds in ((9.9, 20, 90, 80), (10, 19.9, 90, 80),
                       (10, 20, 90.1, 80), (10, 20, 90, 80.1)):
            with self.subTest(bounds=bounds), self.assertRaisesRegex(
                AssertionError, r"title.*frame 12.*exceed safe rectangle"
            ):
                check_bounds(frame=12, label="title", bounds_px=bounds,
                             safe_rect_px=(10, 20, 90, 80))

    def test_rejects_malformed_bounds_and_safe_rectangles(self):
        for malformed in (None, "0123", (0, 0, 2), (0, 0, 2, 2, 2),
                          (False, 0, 2, 2), (0, 0, "2", 2), (0, 0, math.nan, 2),
                          (0, -math.inf, 2, 2), (0, 2, 2, 0), (0, 0, 0, 2)):
            for field in ("bounds_px", "safe_rect_px"):
                rects = {"bounds_px": (0, 0, 2, 2), "safe_rect_px": (0, 0, 2, 2)}
                rects[field] = malformed
                with self.subTest(field=field, rect=malformed), self.assertRaisesRegex(
                    ValueError, r"title.*frame 3"
                ):
                    check_bounds(frame=3, label="title", **rects)


class CountTests(unittest.TestCase):
    def test_correct_first_and_final_frames_do_not_hide_in_between_mismatch(self):
        mismatches = []
        for frame, (displayed, marks) in enumerate(
            ((0, (False, False, False)), (2, (True, False, False)), (3, (True, True, True)))
        ):
            try:
                check_count(frame=frame, label="stations", displayed_count=displayed,
                            actual_count=sum(marks))
            except AssertionError as error:
                mismatches.append(str(error))
        self.assertEqual(mismatches, ["'stations' at frame 1: displayed 2, measured 1"])

    def test_rejects_invalid_counts(self):
        for value in (True, -1, 1.0, "1", math.nan, math.inf, None):
            for field in ("displayed_count", "actual_count"):
                counts = {"displayed_count": 1, "actual_count": 1}
                counts[field] = value
                with self.subTest(field=field, value=value), self.assertRaisesRegex(
                    ValueError, r"stations.*frame 2.*nonnegative integer"
                ):
                    check_count(frame=2, label="stations", **counts)

    def test_rejects_invalid_frame_and_label(self):
        for value in (True, -1, 1.0, "1"):
            with self.subTest(frame=value), self.assertRaisesRegex(ValueError, "frame"):
                check_count(frame=value, label="stations", displayed_count=1, actual_count=1)
        with self.assertRaisesRegex(ValueError, "label"):
            check_count(frame=1, label=" ", displayed_count=1, actual_count=1)


class SyncTests(unittest.TestCase):
    def test_adjacent_frames_pass_in_both_directions_but_extra_drift_fails(self):
        for fps in (24, 30, 60):
            for frame in range(120):
                a, b = frame / fps, (frame + 1) / fps
                for start, end in ((a, b), (b, a)):
                    check_sync(intended_s={"cut": start}, measured_s={"cut": end},
                               tolerance_s=1 / fps)
                with self.assertRaises(AssertionError):
                    check_sync(intended_s={"cut": a}, measured_s={"cut": b + 1/48000},
                               tolerance_s=1 / fps)

    def test_zero_tolerance_demands_identical_timestamps(self):
        with self.assertRaises(AssertionError):
            check_sync(intended_s={"cut": 1.0}, measured_s={"cut": math.nextafter(1., 2.)},
                       tolerance_s=0)

    def test_matches_by_name_and_accepts_both_tolerance_boundaries(self):
        check_sync(intended_s={"title": 1.0, "cut": 0.4},
                   measured_s={"cut": 0.1, "title": 1.3}, tolerance_s=0.3)
        check_sync(intended_s={"cut": 0}, measured_s={"cut": 0}, tolerance_s=0)

    def test_reports_early_and_late_drift(self):
        for time in (0.9, 1.1):
            with self.subTest(time=time), self.assertRaisesRegex(
                AssertionError, r"cue 'cut'.*drift .* exceeds tolerance 0.05 s"
            ):
                check_sync(intended_s={"cut": 1}, measured_s={"cut": time}, tolerance_s=0.05)

    def test_rejects_smallest_float_beyond_tolerance(self):
        with self.assertRaisesRegex(AssertionError, r"cue 'cut'.*exceeds tolerance"):
            check_sync(intended_s={"cut": 0}, measured_s={"cut": math.nextafter(0.1, math.inf)},
                       tolerance_s=0.1)

    def test_reports_missing_and_unexpected_cues(self):
        with self.assertRaisesRegex(
            AssertionError, r"missing measured cues \['cut'\].*unexpected measured cues \['hold'\]"
        ):
            check_sync(intended_s={"cut": 1}, measured_s={"hold": 1}, tolerance_s=0.05)
        with self.assertRaisesRegex(AssertionError, r"missing measured cues \['cut'\]"):
            check_sync(intended_s={"cut": 1}, measured_s={}, tolerance_s=0.05)
        with self.assertRaisesRegex(AssertionError, r"unexpected measured cues \['cut'\]"):
            check_sync(intended_s={}, measured_s={"cut": 1}, tolerance_s=0.05)

    def test_rejects_malformed_cue_sets(self):
        with self.assertRaisesRegex(ValueError, "at least one named cue"):
            check_sync(intended_s={}, measured_s={}, tolerance_s=0)
        with self.assertRaisesRegex(ValueError, "measured cues must map"):
            check_sync(intended_s={"cut": 1}, measured_s=None, tolerance_s=0)
        with self.assertRaisesRegex(ValueError, "intended cues name"):
            check_sync(intended_s={3: 1}, measured_s={"cut": 1}, tolerance_s=0)

    def test_rejects_invalid_times_and_tolerance(self):
        for value in (True, -0.01, "1", None, math.nan, math.inf, -math.inf, 10**400):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, r"cue 'cut' intended time"):
                    check_sync(intended_s={"cut": value}, measured_s={"cut": 1}, tolerance_s=0)
                with self.assertRaisesRegex(ValueError, r"cue 'cut' measured time"):
                    check_sync(intended_s={"cut": 1}, measured_s={"cut": value}, tolerance_s=0)
                with self.assertRaisesRegex(ValueError, "sync tolerance"):
                    check_sync(intended_s={"cut": 1}, measured_s={"cut": 1}, tolerance_s=value)


if __name__ == "__main__":
    unittest.main()
