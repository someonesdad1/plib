'''
Gemini's replacement for scipy's interp1d function.
'''
from __future__ import annotations
from bisect import bisect_right
import math
from typing import Iterable, Sequence
class Interp1d:
    '''Minimal pure-Python 3.11+ replacement for linear interp1d defaults.'''
    def __init__(
        self,
        x: Sequence[float],
        y: Sequence[float],
        *,
        axis: int = -1,
        copy: bool = True,
        bounds_error: bool | None = None,
        fill_value: float | tuple[float, float] | str = math.nan,
    ) -> None:
        if axis not in (-1, 0):
            raise NotImplementedError("Only 1D y along axis=-1 or 0 is supported.")
        x_vals = [float(v) for v in x]
        y_vals = [float(v) for v in y]
        if len(x_vals) < 2 or len(x_vals) != len(y_vals):
            raise ValueError("x and y must be sequences of equal length >= 2.")
        # Sort by x if needed (matches typical monotonic 1D expectations)
        order = sorted(range(len(x_vals)), key=x_vals.__getitem__)
        self.x = [x_vals[i] for i in order] if copy else [x_vals[i] for i in order]
        self.y = [y_vals[i] for i in order] if copy else [y_vals[i] for i in order]
        self.bounds_error = True if bounds_error is None else bounds_error
        self.extrapolate = (
            isinstance(fill_value, str) and fill_value == "extrapolate"
        )
        if self.extrapolate:
            self.fill_below = math.nan
            self.fill_above = math.nan
        elif isinstance(fill_value, tuple):
            self.fill_below, self.fill_above = float(fill_value[0]), float(fill_value[1])
        else:
            fv = float(fill_value)
            self.fill_below = fv
            self.fill_above = fv
    def _interp_scalar(self, xq: float) -> float:
        xs, ys = self.x, self.y
        lo, hi = xs[0], xs[-1]
        if xq < lo:
            if self.bounds_error and not self.extrapolate:
                raise ValueError(f"A value in x_new is below the interpolation range ({lo}).")
            if not self.extrapolate:
                return self.fill_below
            x0, x1, y0, y1 = xs[0], xs[1], ys[0], ys[1]
        elif xq > hi:
            if self.bounds_error and not self.extrapolate:
                raise ValueError(f"A value in x_new is above the interpolation range ({hi}).")
            if not self.extrapolate:
                return self.fill_above
            x0, x1, y0, y1 = xs[-2], xs[-1], ys[-2], ys[-1]
        else:
            idx = bisect_right(xs, xq) - 1
            if idx >= len(xs) - 1:
                return ys[-1]
            x0, x1 = xs[idx], xs[idx + 1]
            y0, y1 = ys[idx], ys[idx + 1]
        if x1 == x0:
            return y0
        t = (xq - x0) / (x1 - x0)
        return y0 + t * (y1 - y0)
    def __call__(self, x_new: float | Iterable[float]) -> float | list[float]:
        if isinstance(x_new, (int, float)):
            return self._interp_scalar(float(x_new))
        return [self._interp_scalar(float(v)) for v in x_new]
