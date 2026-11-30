"""Типы атрибутивных полей для Qt 5 и Qt 6 без импорта QGIS.

В Qt 5 типы были перечислением ``QVariant`` (``QVariant.String``), а в Qt 6
они переехали в ``QMetaType.Type`` (``QMetaType.Type.QString``). Имена в этих
перечислениях тоже различаются: ``String`` против ``QString`` и ``Date``
против ``QDate``. Модуль принимает сами перечисления, поэтому его можно
проверять обычным Python с установленным PyQt5 или PyQt6.
"""

from __future__ import annotations

from typing import Any, Iterable


def build_types(
    meta_type: Any,
    variant: Any,
    meta_names: Iterable[str],
    variant_names: Iterable[str],
) -> frozenset:
    """Собрать существующие типы из QMetaType.Type и QVariant."""

    values = []
    for container, names in (
        (meta_type, meta_names),
        (variant, variant_names),
    ):
        if container is None:
            continue
        for name in names:
            value = getattr(container, name, None)
            if value is not None and value not in values:
                values.append(value)
    return frozenset(values)


def string_field_types(meta_type: Any, variant: Any) -> frozenset:
    """Типы строковых полей QVariant/QMetaType."""

    return build_types(
        meta_type,
        variant,
        ("QString", "String"),
        ("String", "QString"),
    )


def date_field_types(meta_type: Any, variant: Any) -> frozenset:
    """Типы полей даты и даты-времени QVariant/QMetaType."""

    return build_types(
        meta_type,
        variant,
        ("QDate", "QDateTime", "Date", "DateTime"),
        ("Date", "DateTime", "QDate", "QDateTime"),
    )
