"""Правила проверки экстентов слоёв без импорта QGIS.

Модуль работает с обычными числами, поэтому его можно проверять в CI без
установленного QGIS. QGIS-обёртка находится в ``extent_check.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Optional

EMPTY = "empty"
NON_FINITE = "non_finite"
INVALID = "invalid"
DEGENERATE_POLYGON = "degenerate_polygon"
DEGENERATE_LINE = "degenerate_line"
DEGENERATE_RASTER = "degenerate_raster"
OUTSIDE_CRS = "outside_crs"
TRANSFORM_FAILED = "transform_failed"


@dataclass(frozen=True)
class Extent:
    """Прямоугольник в координатах слоя или CRS."""

    xmin: float
    ymin: float
    xmax: float
    ymax: float
    is_null: bool = False

    @property
    def width(self) -> float:
        return self.xmax - self.xmin

    @property
    def height(self) -> float:
        return self.ymax - self.ymin

    @property
    def finite(self) -> bool:
        return all(
            isfinite(value)
            for value in (self.xmin, self.ymin, self.xmax, self.ymax)
        )

    def intersects(self, other: "Extent") -> bool:
        """Проверить пересечение, считая касание допустимым."""

        tolerance = 1e-6
        return not (
            self.xmax < other.xmin - tolerance
            or self.xmin > other.xmax + tolerance
            or self.ymax < other.ymin - tolerance
            or self.ymin > other.ymax + tolerance
        )

    def text(self) -> str:
        if self.is_null:
            return "—"
        return "{:.6f}, {:.6f} — {:.6f}, {:.6f}".format(
            self.xmin,
            self.ymin,
            self.xmax,
            self.ymax,
        )


@dataclass(frozen=True)
class ExtentFinding:
    """Найденная проблема экстента."""

    kind: str
    extent_text: str = ""
    bounds_text: str = ""


def extent_finding(
    extent: Optional[Extent],
    bounds: Optional[Extent],
    geometry_kind: str,
    *,
    comparison: Optional[Extent] = None,
    transform_failed: bool = False,
    is_raster: bool = False,
) -> Optional[ExtentFinding]:
    """Проверить экстент и вернуть первое найденное замечание.

    ``bounds`` задаётся в WGS 84, ``comparison`` — экстент, преобразованный
    в WGS 84. Для географических CRS ``comparison`` не нужен.
    """

    if extent is None or extent.is_null:
        return ExtentFinding(EMPTY)

    text = extent.text()
    if not extent.finite:
        return ExtentFinding(NON_FINITE, text)

    if extent.width < 0 or extent.height < 0:
        return ExtentFinding(INVALID, text)

    if is_raster:
        if extent.width <= 0 or extent.height <= 0:
            return ExtentFinding(DEGENERATE_RASTER, text)
    elif geometry_kind == "polygon":
        if extent.width <= 0 or extent.height <= 0:
            return ExtentFinding(DEGENERATE_POLYGON, text)
    elif geometry_kind == "line":
        if extent.width <= 0 and extent.height <= 0:
            return ExtentFinding(DEGENERATE_LINE, text)

    if transform_failed:
        return ExtentFinding(TRANSFORM_FAILED, text)

    if bounds is not None and not bounds.is_null and bounds.finite:
        tested = comparison if comparison is not None else extent
        if not tested.finite:
            return ExtentFinding(TRANSFORM_FAILED, text)
        if not tested.intersects(bounds):
            return ExtentFinding(
                OUTSIDE_CRS,
                tested.text(),
                bounds.text(),
            )

    return None
