"""Поведенческие проверки выбора типов полей Qt 5 и Qt 6.

Тест не импортирует QGIS: он проверяет чистый модуль ``field_types`` с
настоящими перечислениями PyQt. В CI запускается отдельно под PyQt5 и
PyQt6, поэтому отсутствие ``QMetaType.Type.String`` больше не скрывается.
"""

from __future__ import annotations

import importlib
import os
import unittest

from zgeo.field_types import (
    build_types,
    date_field_types,
    string_field_types,
)


def _load_qt_core():
    requested = os.environ.get("ZGEO_QT_BINDING", "").strip()
    names = [requested] if requested else ["PyQt6", "PyQt5"]
    for name in names:
        try:
            module = importlib.import_module(name + ".QtCore")
        except ImportError:
            if requested:
                raise
            continue
        return module
    return None


_QT_CORE = _load_qt_core()


@unittest.skipUnless(_QT_CORE is not None, "PyQt5/PyQt6 is not installed")
class FieldTypeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.meta_type = _QT_CORE.QMetaType.Type
        self.variant = _QT_CORE.QVariant

    def test_string_types_include_qt6_qstring(self) -> None:
        types = string_field_types(self.meta_type, self.variant)
        self.assertIn(self.meta_type.QString, types)

    def test_string_types_keep_qt5_variant_fallback(self) -> None:
        variant_string = getattr(self.variant, "String", None)
        if variant_string is None:
            self.skipTest("QVariant.String is absent in this Qt version")
        types = string_field_types(None, self.variant)
        self.assertIn(variant_string, types)

    def test_date_types_include_qdate_and_qdatetime(self) -> None:
        types = date_field_types(self.meta_type, self.variant)
        self.assertIn(self.meta_type.QDate, types)
        self.assertIn(self.meta_type.QDateTime, types)

    def test_missing_containers_produce_empty_set(self) -> None:
        self.assertEqual(
            build_types(None, None, ("QString",), ("String",)),
            frozenset(),
        )


if __name__ == "__main__":
    unittest.main()
