"""Проверки QGIS-обёртки экстентов.

Обычный Python не импортирует QGIS, поэтому AST-проверки работают всегда,
а поведенческие тесты выполняются под Python из QGIS и иначе пропускаются.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
import tempfile
import unittest

from zgeo.extent_rules import (
    DEGENERATE_LINE,
    DEGENERATE_POLYGON,
    DEGENERATE_RASTER,
    OUTSIDE_CRS,
)

SOURCE_PATH = Path(__file__).resolve().parents[1] / "extent_check.py"
PANEL_PATH = Path(__file__).resolve().parents[1] / "panel.py"
CHECK_DIALOG_PATH = (
    Path(__file__).resolve().parents[1] / "check_dialog.py"
)


def _module(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))


def _check_key(name: str) -> str:
    for node in _module(CHECK_DIALOG_PATH).body:
        if not isinstance(node, ast.Assign):
            continue
        if len(node.targets) != 1:
            continue
        target = node.targets[0]
        if not isinstance(target, ast.Name) or target.id != name:
            continue
        if isinstance(node.value, ast.Constant):
            return str(node.value.value)
    raise AssertionError("{} is not defined".format(name))


class ExtentCheckSourceTests(unittest.TestCase):
    def test_panel_dispatches_extent_check(self) -> None:
        source = PANEL_PATH.read_text(encoding="utf-8")
        self.assertIn("CHECK_EXTENT", source)
        self.assertIn("inspect_extent", source)
        self.assertIn("if check == CHECK_EXTENT:", source)
        self.assertIn("return inspect_extent(geo_file)", source)

    def test_extent_check_opens_vector_and_raster_layers(self) -> None:
        source = SOURCE_PATH.read_text(encoding="utf-8")
        self.assertIn("vector_layers", source)
        self.assertIn("raster_layers", source)
        self.assertIn("layer.extent()", source)

    def test_projected_extents_are_transformed_to_wgs84(self) -> None:
        source = SOURCE_PATH.read_text(encoding="utf-8")
        self.assertIn("QgsCoordinateTransform", source)
        self.assertIn("transformBoundingBox", source)
        self.assertIn('"EPSG:4326"', source)

    def test_extent_check_uses_crs_bounds(self) -> None:
        source = SOURCE_PATH.read_text(encoding="utf-8")
        self.assertIn("crs.bounds()", source)
        self.assertIn("isGeographic()", source)


class ExtentCheckRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            from qgis.core import QgsApplication
            from zgeo import extent_check
        except Exception as error:
            raise unittest.SkipTest(
                "QGIS is not available: {}".format(error)
            ) from error

        cls.extent_check = extent_check
        cls._app = QgsApplication.instance()
        cls._created_app = False
        if cls._app is None:
            cls._app = QgsApplication([], False)
            cls._app.initQgis()
            cls._created_app = True

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "_created_app", False):
            cls._app.exitQgis()

    def _layer(self, wkt: str, geometry: str, crs: str):
        from qgis.core import QgsFeature, QgsGeometry, QgsVectorLayer

        layer = QgsVectorLayer(
            "{}?crs={}".format(geometry, crs),
            "test",
            "memory",
        )
        self.assertTrue(layer.isValid())
        feature = QgsFeature()
        feature.setGeometry(QgsGeometry.fromWkt(wkt))
        self.assertTrue(layer.dataProvider().addFeatures([feature]))
        layer.updateExtents()
        return layer

    def test_point_at_origin_is_allowed(self) -> None:
        layer = self._layer("Point (0 0)", "Point", "EPSG:4326")
        self.assertIsNone(
            self.extent_check._layer_finding(layer, is_raster=False)
        )

    def test_degenerate_polygon_is_reported(self) -> None:
        layer = self._layer(
            "Polygon ((10 20, 10 20, 10 20, 10 20))",
            "Polygon",
            "EPSG:4326",
        )
        finding = self.extent_check._layer_finding(
            layer,
            is_raster=False,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_POLYGON)

    def test_degenerate_line_is_reported(self) -> None:
        layer = self._layer(
            "LineString (10 20, 10 20)",
            "LineString",
            "EPSG:4326",
        )
        finding = self.extent_check._layer_finding(
            layer,
            is_raster=False,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_LINE)

    def test_zero_raster_extent_is_reported(self) -> None:
        layer = self._layer(
            "Point (10 20)",
            "Point",
            "EPSG:4326",
        )
        finding = self.extent_check._layer_finding(
            layer,
            is_raster=True,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_RASTER)

    def test_geographic_extent_outside_bounds_is_reported(self) -> None:
        layer = self._layer(
            "Point (200 10)",
            "Point",
            "EPSG:4326",
        )
        finding = self.extent_check._layer_finding(
            layer,
            is_raster=False,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, OUTSIDE_CRS)

    def test_projected_extent_outside_zone_is_reported(self) -> None:
        layer = self._layer(
            "Point (1500000 5000000)",
            "Point",
            "EPSG:32637",
        )
        finding = self.extent_check._layer_finding(
            layer,
            is_raster=False,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, OUTSIDE_CRS)

    def test_inspect_extent_reports_geojson_point_outside_bounds(
        self,
    ) -> None:
        from zgeo.scanner import FORMATS, GeoFile

        document = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {},
                    "geometry": {
                        "type": "Point",
                        "coordinates": [200, 10],
                    },
                }
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "outside.geojson"
            path.write_text(json.dumps(document), encoding="utf-8")
            geo_file = GeoFile(
                path=path,
                relative_path=Path(path.name),
                format=FORMATS[".geojson"],
                size=path.stat().st_size,
            )
            issues, applicable = self.extent_check.inspect_extent(geo_file)

        self.assertTrue(applicable)
        self.assertTrue(issues)
        self.assertEqual(issues[0].check, _check_key("CHECK_EXTENT"))
        self.assertEqual(issues[0].layer, "outside")
        self.assertIn("вне области CRS", issues[0].message)


if __name__ == "__main__":
    unittest.main()
