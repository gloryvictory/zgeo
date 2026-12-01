"""Проверка экстентов векторных и растровых слоёв QGIS."""

from __future__ import annotations

import logging
from typing import Iterable, List, Optional, Tuple

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsProject,
    QgsRectangle,
    QgsWkbTypes,
)

from .check_dialog import CHECK_EXTENT
from .extent_rules import (
    DEGENERATE_LINE,
    DEGENERATE_POLYGON,
    DEGENERATE_RASTER,
    EMPTY,
    INVALID,
    NON_FINITE,
    OUTSIDE_CRS,
    Extent,
    ExtentFinding,
    extent_finding,
)
from .file_info import raster_layers, vector_layers
from .quality_check import QualityIssue

_LOGGER = logging.getLogger(__name__)
WGS84 = QgsCoordinateReferenceSystem("EPSG:4326")


def inspect_extent(geo_file) -> Tuple[List[QualityIssue], bool]:
    """Проверить экстенты всех пространственных слоёв файла."""

    issues: List[QualityIssue] = []
    applicable = False

    for layer in _safe_layers(vector_layers, geo_file):
        if not layer.isSpatial():
            continue
        applicable = True
        finding = _layer_finding(layer, is_raster=False)
        if finding is not None:
            issues.append(_issue(layer.name(), finding))

    for layer in _safe_layers(raster_layers, geo_file):
        applicable = True
        finding = _layer_finding(layer, is_raster=True)
        if finding is not None:
            issues.append(_issue(layer.name(), finding))

    return issues, applicable


def _safe_layers(loader, geo_file) -> Iterable[object]:
    try:
        return loader(geo_file)
    except Exception:
        _LOGGER.debug(
            "Could not open layers for the extent check",
            exc_info=True,
        )
        return []


def _layer_finding(layer, *, is_raster: bool) -> Optional[ExtentFinding]:
    try:
        rectangle = layer.extent()
    except Exception:
        _LOGGER.debug(
            "Could not read extent of layer %s",
            layer.name(),
            exc_info=True,
        )
        return None

    extent = _to_extent(rectangle)
    bounds, comparison, transform_failed = _crs_context(
        layer.crs(),
        rectangle,
    )
    return extent_finding(
        extent,
        bounds,
        "raster" if is_raster else _geometry_kind(layer),
        comparison=comparison,
        transform_failed=transform_failed,
        is_raster=is_raster,
    )


def _geometry_kind(layer) -> str:
    try:
        geometry_type = layer.geometryType()
    except Exception:
        _LOGGER.debug("Could not read layer geometry type", exc_info=True)
        return "unknown"

    if geometry_type == QgsWkbTypes.PointGeometry:
        return "point"
    if geometry_type == QgsWkbTypes.LineGeometry:
        return "line"
    if geometry_type == QgsWkbTypes.PolygonGeometry:
        return "polygon"
    return "unknown"


def _crs_context(
    crs,
    rectangle: QgsRectangle,
) -> Tuple[Optional[Extent], Optional[Extent], bool]:
    """Вернуть границы CRS, экстент в WGS 84 и признак ошибки."""

    if crs is None or not crs.isValid():
        return None, None, False

    bounds = _crs_bounds(crs)
    if bounds is None:
        return None, None, False

    if crs.isGeographic():
        return bounds, None, False

    try:
        transform = QgsCoordinateTransform(
            crs,
            WGS84,
            QgsProject.instance(),
        )
        transformed = transform.transformBoundingBox(rectangle)
        comparison = _to_extent(transformed)
        if (
            comparison is None
            or comparison.is_null
            or not comparison.finite
        ):
            return bounds, None, True
        return bounds, comparison, False
    except Exception:
        _LOGGER.debug(
            "Could not transform the extent to WGS 84",
            exc_info=True,
        )
        return bounds, None, True


def _crs_bounds(crs) -> Optional[Extent]:
    try:
        rectangle = crs.bounds()
    except Exception:
        _LOGGER.debug("Could not read CRS bounds", exc_info=True)
        return None
    if rectangle is None or rectangle.isNull():
        return None
    extent = _to_extent(rectangle)
    if extent is None or not extent.finite:
        return None
    return extent


def _to_extent(rectangle: Optional[QgsRectangle]) -> Optional[Extent]:
    if rectangle is None:
        return None
    try:
        return Extent(
            rectangle.xMinimum(),
            rectangle.yMinimum(),
            rectangle.xMaximum(),
            rectangle.yMaximum(),
            is_null=bool(rectangle.isNull()),
        )
    except Exception:
        _LOGGER.debug("Could not read rectangle coordinates", exc_info=True)
        return None


def _issue(layer_name: str, finding: ExtentFinding) -> QualityIssue:
    if finding.kind == EMPTY:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: экстент пуст",
            (layer_name,),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == NON_FINITE:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: экстент содержит NaN/Inf: {}",
            (layer_name, finding.extent_text),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == INVALID:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: некорректный экстент: {}",
            (layer_name, finding.extent_text),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == DEGENERATE_POLYGON:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: вырожденный экстент полигонального слоя: {}",
            (layer_name, finding.extent_text),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == DEGENERATE_LINE:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: экстент линейного слоя вырожден в точку: {}",
            (layer_name, finding.extent_text),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == DEGENERATE_RASTER:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: вырожденный экстент растра: {}",
            (layer_name, finding.extent_text),
            layer=layer_name,
            location="Экстент",
        )
    if finding.kind == OUTSIDE_CRS:
        return QualityIssue(
            CHECK_EXTENT,
            "Слой «{}»: экстент вне области CRS: {} "
            "(границы CRS: {})",
            (layer_name, finding.extent_text, finding.bounds_text),
            layer=layer_name,
            location="Экстент",
        )
    return QualityIssue(
        CHECK_EXTENT,
        "Слой «{}»: не удалось проверить экстент в области CRS: {}",
        (layer_name, finding.extent_text),
        layer=layer_name,
        location="Экстент",
    )
