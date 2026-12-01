"""Поведенческие проверки правил экстентов без QGIS."""

from __future__ import annotations

import unittest

from zgeo.extent_rules import (
    DEGENERATE_LINE,
    DEGENERATE_POLYGON,
    DEGENERATE_RASTER,
    EMPTY,
    INVALID,
    NON_FINITE,
    OUTSIDE_CRS,
    TRANSFORM_FAILED,
    Extent,
    extent_finding,
)

WORLD = Extent(-180.0, -90.0, 180.0, 90.0)


class ExtentRulesTests(unittest.TestCase):
    def test_null_extent_is_empty(self) -> None:
        finding = extent_finding(
            Extent(0.0, 0.0, 0.0, 0.0, is_null=True),
            WORLD,
            "polygon",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, EMPTY)

    def test_point_extent_at_origin_is_allowed(self) -> None:
        self.assertIsNone(
            extent_finding(
                Extent(0.0, 0.0, 0.0, 0.0),
                WORLD,
                "point",
            )
        )

    def test_polygon_zero_extent_is_degenerate(self) -> None:
        finding = extent_finding(
            Extent(10.0, 20.0, 10.0, 20.0),
            WORLD,
            "polygon",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_POLYGON)

    def test_line_zero_extent_is_degenerate(self) -> None:
        finding = extent_finding(
            Extent(10.0, 20.0, 10.0, 20.0),
            WORLD,
            "line",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_LINE)

    def test_horizontal_line_is_not_degenerate(self) -> None:
        self.assertIsNone(
            extent_finding(
                Extent(10.0, 20.0, 30.0, 20.0),
                WORLD,
                "line",
            )
        )

    def test_raster_zero_extent_is_degenerate(self) -> None:
        finding = extent_finding(
            Extent(10.0, 20.0, 10.0, 20.0),
            WORLD,
            "raster",
            is_raster=True,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, DEGENERATE_RASTER)

    def test_non_finite_extent_is_reported(self) -> None:
        finding = extent_finding(
            Extent(float("nan"), 0.0, 1.0, 1.0),
            WORLD,
            "polygon",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, NON_FINITE)

    def test_negative_size_is_invalid(self) -> None:
        finding = extent_finding(
            Extent(10.0, 10.0, 5.0, 20.0),
            WORLD,
            "polygon",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, INVALID)

    def test_extent_outside_crs_is_reported(self) -> None:
        finding = extent_finding(
            Extent(190.0, 10.0, 200.0, 20.0),
            WORLD,
            "polygon",
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, OUTSIDE_CRS)
        self.assertIn("190.000000", finding.extent_text)
        self.assertIn("180.000000", finding.bounds_text)

    def test_touching_crs_boundary_is_allowed(self) -> None:
        self.assertIsNone(
            extent_finding(
                Extent(180.0, 10.0, 190.0, 20.0),
                WORLD,
                "polygon",
            )
        )

    def test_small_rounding_beyond_boundary_is_allowed(self) -> None:
        self.assertIsNone(
            extent_finding(
                Extent(180.0000005, 10.0, 190.0, 20.0),
                WORLD,
                "polygon",
            )
        )

    def test_comparison_extent_is_used_for_projected_layers(self) -> None:
        self.assertIsNone(
            extent_finding(
                Extent(500000.0, 5000000.0, 600000.0, 5100000.0),
                WORLD,
                "polygon",
                comparison=Extent(10.0, 10.0, 11.0, 11.0),
            )
        )
        finding = extent_finding(
            Extent(500000.0, 5000000.0, 600000.0, 5100000.0),
            Extent(36.0, 0.0, 42.0, 84.0),
            "polygon",
            comparison=Extent(50.0, 10.0, 51.0, 11.0),
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, OUTSIDE_CRS)

    def test_transform_failure_is_reported(self) -> None:
        finding = extent_finding(
            Extent(500000.0, 5000000.0, 600000.0, 5100000.0),
            WORLD,
            "polygon",
            transform_failed=True,
        )
        self.assertIsNotNone(finding)
        self.assertEqual(finding.kind, TRANSFORM_FAILED)


if __name__ == "__main__":
    unittest.main()
