"""Check measured picture and timing values from a renderer."""

from collections.abc import Mapping, Sequence
from math import isfinite, ulp
from numbers import Integral, Real


def _named(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")


def _nonnegative_int(value: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 0:
        raise ValueError(f"{field} must be a nonnegative integer")


def _finite_number(value: float, field: str) -> float:
    message = f"{field} must be a finite number"
    if not isinstance(value, Real) or isinstance(value, bool):
        raise ValueError(message)
    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError(message) from error
    if not isfinite(number):
        raise ValueError(message)
    return number


def _rectangle(
    rect: Sequence[float], field: str
) -> tuple[float, float, float, float]:
    if (
        not isinstance(rect, Sequence)
        or isinstance(rect, (str, bytes, bytearray))
        or len(rect) != 4
    ):
        raise ValueError(f"{field} must contain left, top, right, bottom")
    left, top, right, bottom = (_finite_number(value, field) for value in rect)
    if left >= right or top >= bottom:
        raise ValueError(f"{field} must have positive width and height")
    return left, top, right, bottom


def check_bounds(
    *, frame: int, label: str, bounds_px: Sequence[float], safe_rect_px: Sequence[float]
) -> None:
    """Require transformed pixel bounds inside the safe rectangle, including edges."""
    _named(label, "label")
    _nonnegative_int(frame, f"{label!r} frame")
    location = f"{label!r} at frame {frame}"
    bounds = _rectangle(bounds_px, f"{location} bounds")
    safe = _rectangle(safe_rect_px, f"{location} safe rectangle")
    left, top, right, bottom = bounds
    safe_left, safe_top, safe_right, safe_bottom = safe
    if left < safe_left or top < safe_top or right > safe_right or bottom > safe_bottom:
        raise AssertionError(f"{location}: bounds {bounds} px exceed safe rectangle {safe} px")


def check_count(
    *, frame: int, label: str, displayed_count: int, actual_count: int
) -> None:
    """Require the rendered integer to match the measured count on this frame."""
    _named(label, "label")
    _nonnegative_int(frame, f"{label!r} frame")
    location = f"{label!r} at frame {frame}"
    _nonnegative_int(displayed_count, f"{location} displayed count")
    _nonnegative_int(actual_count, f"{location} actual count")
    if displayed_count != actual_count:
        raise AssertionError(
            f"{location}: displayed {displayed_count}, measured {actual_count}"
        )


def _seconds(value: float, field: str) -> float:
    number = _finite_number(value, field)
    if number < 0:
        raise ValueError(f"{field} must be nonnegative")
    return number


def check_sync(
    *,
    intended_s: Mapping[str, float],
    measured_s: Mapping[str, float],
    tolerance_s: float,
) -> None:
    """Require matching named cues within the inclusive tolerance in seconds."""
    tolerance = _seconds(tolerance_s, "sync tolerance")
    for cues, field in ((intended_s, "intended cues"), (measured_s, "measured cues")):
        if not isinstance(cues, Mapping):
            raise ValueError(f"{field} must map cue names to seconds")
        for cue in cues:
            _named(cue, f"{field} name")
    missing = sorted(intended_s.keys() - measured_s.keys())
    unexpected = sorted(measured_s.keys() - intended_s.keys())
    if missing or unexpected:
        raise AssertionError(
            f"cue sets differ: missing measured cues {missing}, unexpected measured cues {unexpected}"
        )
    if not intended_s:
        raise ValueError("sync check requires at least one named cue")
    for cue, intended in intended_s.items():
        expected = _seconds(intended, f"cue {cue!r} intended time")
        measured = _seconds(measured_s[cue], f"cue {cue!r} measured time")
        drift = abs(measured - expected)
        # Two frame times rounded independently can differ by just over a frame.
        # A zero origin entails no subtraction error. Zero tolerance is exact.
        rounding = ulp(expected) + ulp(measured) if min(expected, measured, tolerance) > 0 else 0
        if drift > tolerance + rounding:
            raise AssertionError(
                f"cue {cue!r}: measured {measured} s, intended {expected} s, "
                f"drift {drift} s exceeds tolerance {tolerance} s"
            )
