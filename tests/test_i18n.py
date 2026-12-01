"""Проверки переключения языка и перевода строк."""

from __future__ import annotations

import ast
from pathlib import Path
import unittest

from zgeo.formatting import format_size
from zgeo.i18n import (
    EN_TRANSLATIONS,
    LANGUAGE_EN,
    LANGUAGE_RU,
    category_label,
    get_language,
    normalize_language,
    set_language,
    tr,
)
from zgeo.stats import build_size_distribution


class I18nTests(unittest.TestCase):
    def setUp(self) -> None:
        set_language(LANGUAGE_RU)

    def tearDown(self) -> None:
        set_language(LANGUAGE_RU)

    def test_russian_is_default_and_source_language(self) -> None:
        self.assertEqual(get_language(), LANGUAGE_RU)
        self.assertEqual(tr("Выбрать папку"), "Выбрать папку")

    def test_english_translation_and_formatting(self) -> None:
        set_language(LANGUAGE_EN)
        self.assertEqual(tr("Выбрать папку"), "Select folder")
        self.assertEqual(
            tr("Файлов: {} · {}", 3, "1.5 МБ"),
            "Files: 3 · 1.5 МБ",
        )

    def test_language_normalization(self) -> None:
        self.assertEqual(normalize_language("EN"), LANGUAGE_EN)
        self.assertEqual(normalize_language("en_US"), LANGUAGE_EN)
        self.assertEqual(normalize_language("ru"), LANGUAGE_RU)
        self.assertEqual(normalize_language(None), LANGUAGE_RU)

    def test_check_dialog_strings_are_translated(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Проверки",
            "Качество пространственных данных",
            "Качество атрибутивных данных",
            "Проверки геометрии, системы координат, файлов и наборов "
            "данных.",
            "Проверки имён полей, дублей имён и заполненности атрибутов.",
            "Выполнить выбранные проверки",
            "По умолчанию",
            "Отметить все проверки закладки",
            "Снять все отметки закладки",
            "Вернуть отметки проверок по умолчанию",
            "Выберите проверки",
            "Отметьте проверки, которые нужно выполнить для найденных файлов. Нажмите «i» справа, чтобы открыть подробное описание с примерами.",
            "Уточнить размер",
            "Считает полный размер каждого набора данных с учётом "
            "сопутствующих файлов.",
            "Уточнить систему координат и проверить СК",
            "Читает систему координат слоёв, обновляет колонку "
            "«Система координат» и отмечает отсутствующую, неизвестную "
            "или смешанную СК.",
            "Уточнить количество элементов",
            "Считает количество элементов и обновляет колонку "
            "«Элементов».",
            "Проверка JSON на формат GEOJSON",
            "Проверяет файлы .json и .geojson по полю type. Файлы, "
            "не являющиеся GeoJSON, исключаются из списка.",
            "Проверка GeoJSON",
            "Проверяет координаты, замкнутость колец, bbox и "
            "структуру Feature/GeometryCollection в файлах "
            "GeoJSON.",
            "Ошибок GeoJSON: {} (координаты: {}, кольца: {}, "
            "bbox: {}, структура: {})",
            "Кольцо не замкнуто: первая и последняя точки "
            "не совпадают",
            "Долгота вне диапазона [-180, 180]: {}",
            "Широта вне диапазона [-90, 90]: {}",
            "Проверка имён полей",
            "Проверяет нелатинские символы, длину имени (не более "
            "10 символов DBF), пробелы, недопустимые символы и дубли "
            "после усечения.",
            "Проверка дублей имён полей",
            "Ищет имена атрибутивных полей, совпадающие без учёта "
            "регистра в одном слое.",
            "Для каждого векторного слоя ZGeo сравнивает имена "
            "полей после приведения к нижнему регистру. Поля "
            "Name и name считаются дублями.",
            "Сравнение выполняется только внутри одного слоя; "
            "одинаковые имена в разных слоях не считаются дублями.",
            "Поля Name и name в одном слое — отмечается дубль.",
            "Поля CODE и code в одном слое — отмечается дубль.",
            "Поле name в двух разных слоях — дублем не считается.",
            "Проверка набора данных",
            "Проверяет обязательные файлы набора, наличие .cpg и "
            "корректность указанной кодировки DBF.",
            "Проверка метаданных и CRS",
            "Проверяет наличие .prj и .cpg у SHP, .aux.xml и .ovr "
            "у растров, файла привязки .tfw/.tifw/.wld при "
            "отсутствии CRS, а также устаревшие CRS, единицы и "
            "порядок осей.",
            "Проверка .prj-файла",
            "Проверяет наличие файла .prj, его читаемость и "
            "согласованность с системой координат слоя.",
            "Нет файла .prj: система координат слоя не закреплена",
            "Файл .prj пуст: система координат не указана",
            "Файл .prj не содержит корректного WKT: {}",
            "Тип системы координат в .prj не совпадает с CRS слоя: "
            "в .prj {}, у слоя {}",
            "Файл .prj не соответствует CRS слоя: в .prj EPSG:{}, "
            "у слоя {}",
            "Проверка валидности геометрий",
            "Ищет самопересечения, незамкнутые кольца, пустые и "
            "null-геометрии.",
            "Проверка имён и путей файлов",
            "Проверяет длину пути, недопустимые символы и "
            "зарезервированные имена, совпадения имён без учёта "
            "регистра и осиротевшие сопутствующие файлы.",
            "Длина полного пути {} символов — больше {} "
            "(ограничение Windows)",
            "Недопустимые символы в имени файла: {}",
            "Имя файла зарезервировано в Windows: {}",
            "Имя файла заканчивается пробелом или точкой",
            "Имена файлов различаются только регистром: {}",
            "Осиротевший сопутствующий файл: {} — основной файл не "
            "найден",
            "Проверка дублей объектов",
            "Ищет объекты с полностью совпадающей геометрией.",
            "Дубль геометрии объекта {} — совпадает с объектом {}",
            "Слой «{}»: дублей по геометрии: {}, групп: {}",
            "Проверка координат",
            "Ищет NaN/Inf, слишком большие значения, перепутанные "
            "широту и долготу и координаты вне допустимого диапазона "
            "CRS.",
            "Выполнить",
            "Отмена",
            "Уточнение данных",
            "Уточнение размера",
            "Уточнение системы координат",
            "Уточнение количества элементов",
            "{}: 0 из {}",
            "{}: {} из {}",
            "{}: {} из {} · {}",
            "{} завершено. Файлов: {}",
            "{} прервано: {} из {}",
            "Нет файлов для выбранных проверок",
            "Проверки: уточнить размер, систему координат и количество "
            "элементов, проверить читаемость файлов, JSON и GeoJSON, имена "
            "полей, дубли имён полей, заполненность атрибутов, "
            "поля-пустышки, управляющие и невидимые символы, смешанные типы "
            "в поле, имена и пути файлов, набор данных, целостность "
            "GeoPackage/SQLite, метаданные и CRS, .prj, геометрии, "
            "топологию, дубли, координаты.",
            "Проверка JSON на формат GeoJSON: 0 из {}",
            "Проверка JSON: {} из {} · {}",
            "Проверка JSON: {} из {}",
            "Проверка не выполнена для слоя «{}»: {}",
            "Проверка JSON завершена: проверено {} · исключено {}",
            "Проверка JSON завершена: все файлы соответствуют GeoJSON. "
            "Проверено: {}",
            "Проверка JSON прервана: проверено {} из {} · исключено {}",
            "Проверка JSON выполняется…",
            "Прервать проверку JSON",
            "Нет JSON-файлов для проверки",
            "Все найденные файлы исключены проверками.",
            "Нет файлов для построения диаграмм.",
            "Ход выполнения",
            "Система координат не уточнена. Нажмите «Проверки».",
            "Количество элементов не уточнено. Нажмите «Проверки».",
            "Размер основного файла: {} Б. Нажмите «Проверки», чтобы "
            "уточнить полный размер.",
            "Проверки не выполнялись. Нажмите «Проверки».",
            "Проверка выполняется…",
            "Проверки выполняются…",
            "Проверки: 0 из {}",
            "Проверки: {} из {}",
            "Проверки: {} из {} · {}",
            "Проверки: {}",
            "Текущая проверка",
            "Проверки завершены: файлов {} · с проблемами {}",
            "Проверки завершены: проблем не найдено. Файлов: {}",
            "Проверки прерваны: обработано {} из {} · проблем {}",
            "Проверка не применима к этому файлу.",
            "Проблем не найдено.",
            "Идёт проверка…",
            "Прервать проверки",
            "Проблемы",
            "Да — найдены проблемы; Нет — проблем не найдено; "
            "— — проверка не применима.",
            "Показывать только файлы, у которых проверки нашли проблемы",
            "В наборе отсутствуют файлы: {}",
            "Не удалось прочитать заголовок DBF",
            "Нет файла .cpg: кодировка DBF не указана",
            "Файл .cpg пуст: кодировка DBF не указана",
            "Неизвестная кодировка в .cpg: {}",
            "В наборе отсутствует файл метаданных: {}",
            "Нет вспомогательных метаданных: {}",
            "Нет файла привязки .tfw/.tifw/.wld: растровая привязка "
            "не найдена",
            "Слой «{}»: система координат не определена",
            "Слой «{}»: устаревшая система координат {} — {}",
            "Слой «{}»: система координат без кода EPSG/авторитета",
            "Слой «{}»: не метрические единицы CRS: {}",
            "Слой «{}»: для географической CRS ожидаются градусы, "
            "указано: {}",
            "Слой «{}»: нестандартный порядок осей CRS (YX)",
            "Поле «{}»: длина {} больше {} символов (ограничение DBF)",
            "Поле «{}»: содержит пробел",
            "Поле «{}»: недопустимые символы: {}",
            "Слой «{}»: после усечения до {} символов совпадают "
            "имена полей: {}",
            "Слой «{}»: имена полей совпадают без учёта регистра: {}",
            "У части слоёв не определена система координат",
            "Смешанные системы координат: {}",
            "Слой «{}»: некорректных геометрий: {} (самопересечения: {}, "
            "незамкнутые кольца: {}, прочие: {}), пустых: {}, "
            "null-геометрий: {}",
            "Слой «{}»: координаты — NaN/Inf: {}, слишком большие: {}, "
            "вне диапазона CRS: {}, похоже на перепутанные широту и "
            "долготу: {}",
            "Система координат не определена",
            "Нелатинское имя поля: {}",
            "Геометрия отсутствует (null)",
            "Пустая геометрия",
            "Незамкнутое кольцо",
            "Самопересечение",
            "Некорректная геометрия: {}",
            "Не удалось проверить геометрию",
            "Координата NaN/Inf",
            "Слишком большая координата",
            "Похоже на перепутанные широту и долготу",
            "Координата вне диапазона CRS",
            "Вершина {}",
            "Полный путь",
            "Идентификатор объекта",
            "Где ошибка",
            "Описание ошибки",
            "Статистика проверок",
            "Проверка",
            "Файлов с проблемами",
            "Ошибок",
            "Время проверки",
            "Операция",
            "Файлов",
            "Время",
            "Время, с",
            "Файлов/с",
            "Файлов/мин",
            "Статус",
            "Завершено",
            "Прервано",
            "Итого по папке",
            "менее 1 секунды",
            "секунда",
            "секунды",
            "секунд",
            "минута",
            "минуты",
            "минут",
            "час",
            "часа",
            "часов",
            "Проверка JSON на формат GeoJSON",
            "Скопировать в …",
            "Скопировать выбранные файлы и сопутствующие файлы "
            "в папку",
            "Выберите папку для копирования",
            "Копирование файлов…",
            "Копирование: {}\n{} из {}",
            "Копирование отменено",
            "Копирование отменено: {} из {}",
            "Файлы уже находятся в выбранной папке",
            "В выбранных файлах есть совпадающие имена:\n{}\n\n"
            "Скопируйте их по отдельности.",
            "В папке назначения уже есть файлы:\n{}\n\n"
            "Заменить их?",
            "Не удалось скопировать файлы:\n\n{}",
            "Не удалось открыть папку:\n\n{}",
            "Скопировано файлов: {}",
            "Скопировано файлов: {}; ошибок: {}",
            "Экспорт",
            "Экспорт в HTML",
            "Экспортировать список в Excel или HTML",
            "Экспорт списка в HTML…",
            "{}_файлы.html",
            "ZGeo — экспорт данных",
            "Сформировано: {}",
            "Строк: {}",
            "Прервать уточнение данных",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr(
                "Описание проверки: {}",
                tr("Уточнить размер"),
            ),
            "Check description: Refine size",
        )

    def test_check_dialog_sources_have_english_translations(self) -> None:
        path = Path(__file__).resolve().parents[1] / "check_dialog.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name) or function.id != "tr":
                continue
            if not node.args:
                continue
            argument = node.args[0]
            if isinstance(argument, ast.Constant) and isinstance(
                argument.value, str
            ):
                sources.add(argument.value)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_problem_navigation_messages_have_english_translations(
        self,
    ) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "problem_navigation.py"
        )
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name) or function.id != "tr":
                continue
            if not node.args:
                continue
            argument = node.args[0]
            if isinstance(argument, ast.Constant) and isinstance(
                argument.value, str
            ):
                sources.add(argument.value)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_geojson_quality_messages_have_english_translations(
        self,
    ) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "geojson_quality.py"
        )
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name):
                continue
            if function.id != "QualityIssue":
                continue
            for keyword in node.keywords:
                if keyword.arg != "message":
                    continue
                if isinstance(keyword.value, ast.Constant) and isinstance(
                    keyword.value.value, str
                ):
                    sources.add(keyword.value.value)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_extent_check_messages_have_english_translations(
        self,
    ) -> None:
        path = Path(__file__).resolve().parents[1] / "extent_check.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name):
                continue
            if function.id != "QualityIssue":
                continue
            if (
                len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                sources.add(node.args[1].value)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_quality_check_messages_have_english_translations(
        self,
    ) -> None:
        path = Path(__file__).resolve().parents[1] / "quality_check.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name):
                continue
            if function.id != "QualityIssue":
                continue
            message = None
            if (
                len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                message = node.args[1].value
            for keyword in node.keywords:
                if keyword.arg != "message":
                    continue
                if isinstance(keyword.value, ast.Constant) and isinstance(
                    keyword.value.value, str
                ):
                    message = keyword.value.value
            if message:
                sources.add(message)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])


    def test_control_character_messages_have_english_translations(
        self,
    ) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Управляющие и невидимые символы",
            "Слой «{}»: в поле «{}» управляющие или невидимые символы "
            "найдены у {} из {} объектов: {}",
            "Слой «{}»: в поле «{}» управляющие или невидимые символы "
            "найдены у {} из {} объектов: {}; пример: «{}»",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Управляющие и невидимые символы"),
            "Control and invisible characters",
        )


    def test_attribute_duplicate_messages_have_english_translations(
        self,
    ) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Дубли по атрибутам (очень долго!)",
            "Подробный список",
            "Не удалось открыть объект: {}",
            "Закрыть",
            "Слой «{}»: полные дубли строк — объектов {} с полностью "
            "совпадающими атрибутами (объекты: {})",
            "Слой «{}»: дубли составного ключа по текстовым полям — "
            "объектов {} с одинаковыми значениями (объекты: {})",
            "Слой «{}»: поле «{}» — значения совпадают без учёта регистра и "
            "лишних пробелов: {} (объектов {} из {})",
            "Слой «{}»: поле «{}» — частичное вхождение: «{}» входит в «{}» "
            "({}%, объекты: {})",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Дубли по атрибутам (очень долго!)"),
            "Attribute duplicates (very slow!)",
        )


    def test_blank_string_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Пустые строки",
            "Слой «{}»: пустые строки вместо NULL — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: пустые строки у {} из {} объектов ({}%)",
            "{} — {} из {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(tr("Пустые строки"), "Blank strings")


    def test_edge_space_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Пробелы по краям значений",
            "Слой «{}»: пробелы по краям значений — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: пробелы по краям у {} из {} объектов ({}%); "
            "в начале {}, в конце {}",
            "Поле «{}»: пробелы по краям у {} из {} объектов ({}%); "
            "в начале {}, в конце {}; пример: {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Пробелы по краям значений"), "Leading and trailing spaces"
        )


    def test_inner_space_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Двойные пробелы внутри значений",
            "Слой «{}»: двойные пробелы внутри значений — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: двойные пробелы внутри значений у {} из {} "
            "объектов ({}%)",
            "Поле «{}»: двойные пробелы внутри значений у {} из {} "
            "объектов ({}%); пример: {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Двойные пробелы внутри значений"), "Double spaces inside values"
        )


    def test_numeric_text_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Числа, записанные как текст",
            "Слой «{}»: числа, записанные как текст — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: числа, записанные как текст, у {} из {} "
            "объектов ({}%); целых {}, дробных {}",
            "Поле «{}»: числа, записанные как текст, у {} из {} "
            "объектов ({}%); целых {}, дробных {}; пример: «{}»",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Числа, записанные как текст"), "Numbers stored as text"
        )


    def test_mixed_type_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Смешанные типы в поле",
            "{} — числа {}, текст {}",
            "Слой «{}»: смешанные типы в поле — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: смешанные типы — числа: {} ({}%), "
            "текст: {} ({}%) из {} объектов",
            "Поле «{}»: смешанные типы — числа: {} ({}%), "
            "текст: {} ({}%) из {} объектов; примеры: «{}» и «{}»",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Смешанные типы в поле"), "Mixed types in a field"
        )


    def test_text_length_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Аномальная длина текста",
            "Слой «{}»: аномальная длина текста — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: значения аномальной длины у {} из {} "
            "объектов ({}%); среднее {}, отклонение {}, самая длинная "
            "{} символов (объекты: {})",
            "Поле «{}»: значения аномальной длины у {} из {} "
            "объектов ({}%); среднее {}, отклонение {}, самая длинная "
            "{} символов (объекты: {}); пример: {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Аномальная длина текста"), "Abnormal text length"
        )


    def test_date_range_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Даты вне разумного диапазона",
            "Слой «{}»: даты вне разумного диапазона — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: даты вне разумного диапазона у {} из {} "
            "объектов ({}%); годы от {} до {} (объекты: {}); "
            "значения: {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Даты вне разумного диапазона"),
            "Dates outside a reasonable range",
        )


    def test_project_button_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Добавить в текущий проект",
            "Добавить выбранные файлы слоями в текущий проект",
            "Добавляю файлы в проект: {}",
            "Добавлено слоёв в проект: {}",
            "Слои уже есть в проекте: {}",
            "Добавлено слоёв в проект: {} · уже есть: {}",
            "Не удалось добавить слои:\n\n{}",
            "Нечего добавлять: выбранные файлы не открылись",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Добавить в текущий проект"), "Add to current project"
        )


    def test_suspicious_field_name_messages_have_english_translations(
        self,
    ) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Подозрительные имена полей",
            "Слой «{}»: подозрительное имя поля «{}» — {}",
            "имя обозначает отсутствующее значение",
            "имя состоит только из цифр",
            "техническое имя после импорта",
            "имя поля пустое",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Подозрительные имена полей"), "Suspicious field names"
        )


    def test_text_encoding_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Кодировка текста (кракозябры)",
            "Слой «{}»: текст в неверной кодировке — "
            "затронуто полей {} из {}: {}",
            "Поле «{}»: текст в неверной кодировке у {} из {} "
            "объектов ({}%); пример: «{}»",
            "Поле «{}»: текст в неверной кодировке у {} из {} "
            "объектов ({}%); пример: «{}», исправляется на «{}»",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Кодировка текста (кракозябры)"), "Text encoding (mojibake)"
        )

    def test_content_mismatch_messages_have_english_translations(
        self,
    ) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Несоответствие расширения и содержимого",
            "Файл «{}»: расширение {} не соответствует содержимому — "
            "в файле {}",
            "база SQLite",
            "ZIP-архив",
            "растровое изображение TIFF",
            "файл Shapefile",
            "текст JSON",
            "двоичные данные неизвестного формата",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Несоответствие расширения и содержимого"),
            "Extension and content mismatch",
        )

    def test_combined_duplicate_messages_have_english_translations(
        self,
    ) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Дубли по атрибутам и геометрии",
            "Дубль по атрибутам и геометрии: объект {} совпадает с объектом {}",
            "Слой «{}»: дублей по атрибутам и геометрии: {}, групп: {}",
            "Для таблиц без геометрии проверка не применяется.",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Дубли по атрибутам и геометрии"),
            "Attribute and geometry duplicates",
        )

    def test_navigation_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Загрузить в текущий проект и показать на карте",
            "Загружаю объекты в проект: {}",
            "Не удалось показать объекты: {}",
            "Загружено слоёв: {} · выбрано объектов: {}",
            "Открыто файлов: {}",
            "Ошибок: {}",
            "В выбранной ячейке нет объектов для показа",
            "Открыт слой «{}», выбрано объектов: {}",
            "Объекты не найдены, показан весь слой «{}»",
            "Не удалось открыть слой «{}»: {}",
            "Открыт слой «{}», выбран объект {}",
            "Объект {} не найден, показан весь слой «{}»",
            "Открыт слой «{}»",
            "Открыт файл: {}",
            "Файл показан в проводнике: {}",
            "Открыта папка: {}",
            "Не удалось открыть: {}",
        )
        for source in sources:
            translated = tr(source)
            self.assertNotEqual(translated, source)
            self.assertNotIn("Провер", translated)
        self.assertEqual(
            tr("Загрузить в текущий проект и показать на карте"),
            "Load into the current project and show on the map",
        )

    def test_readability_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        sources = (
            "Файл не найден или недоступен",
            "Файл пуст (0 байт)",
            "QGIS не смог открыть файл: нет доступных слоёв",
            "QGIS не смог открыть файл{}",
            "Не удалось прочитать объект из слоя «{}»{}",
            "Не удалось прочитать данные растра «{}»{}",
        )
        for source in sources:
            self.assertNotEqual(tr(source), source)

    def test_gpkg_messages_have_english_translations(self) -> None:
        set_language(LANGUAGE_EN)
        path = Path(__file__).resolve().parents[1] / "gpkg_check.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name):
                continue
            if function.id != "QualityIssue":
                continue
            message = None
            if (
                len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                message = node.args[1].value
            for keyword in node.keywords:
                if keyword.arg != "message":
                    continue
                if isinstance(keyword.value, ast.Constant) and isinstance(
                    keyword.value.value, str
                ):
                    message = keyword.value.value
            if message:
                sources.add(message)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_topology_messages_have_english_translations(
        self,
    ) -> None:
        path = Path(__file__).resolve().parents[1] / "topology_check.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        sources = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            function = node.func
            if not isinstance(function, ast.Name):
                continue
            if function.id != "QualityIssue":
                continue
            message = None
            if (
                len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                message = node.args[1].value
            for keyword in node.keywords:
                if keyword.arg != "message":
                    continue
                if isinstance(keyword.value, ast.Constant) and isinstance(
                    keyword.value.value, str
                ):
                    message = keyword.value.value
            if message:
                sources.add(message)
        missing = sorted(
            source
            for source in sources
            if source not in EN_TRANSLATIONS
        )
        self.assertEqual(missing, [])

    def test_translations_have_no_duplicate_keys(self) -> None:
        path = Path(__file__).resolve().parents[1] / "i18n.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        duplicates = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            if not isinstance(node.value, ast.Dict):
                continue
            if len(node.targets) != 1:
                continue
            target = node.targets[0]
            if not isinstance(target, ast.Name):
                continue
            if not target.id.endswith("TRANSLATIONS"):
                continue
            keys = [
                key.value
                for key in node.value.keys
                if isinstance(key, ast.Constant)
                and isinstance(key.value, str)
            ]
            repeated = sorted(
                key for key in set(keys) if keys.count(key) > 1
            )
            if repeated:
                duplicates[target.id] = repeated
        self.assertEqual(duplicates, {})

    def test_category_labels(self) -> None:
        self.assertEqual(category_label("vector"), "Векторные данные")
        set_language(LANGUAGE_EN)
        self.assertEqual(category_label("vector"), "Vector data")
        self.assertEqual(category_label("unknown"), "unknown")

    def test_size_units_follow_language(self) -> None:
        self.assertEqual(format_size(1536), "1.5 КБ")
        set_language(LANGUAGE_EN)
        self.assertEqual(format_size(1536), "1.5 KB")
        self.assertEqual(format_size(1024 ** 2), "1 MB")

    def test_size_buckets_follow_language(self) -> None:
        self.assertEqual(
            build_size_distribution([])[0].label, "До 1 МБ"
        )
        set_language(LANGUAGE_EN)
        self.assertEqual(
            build_size_distribution([])[0].label, "Up to 1 MB"
        )


if __name__ == "__main__":
    unittest.main()
