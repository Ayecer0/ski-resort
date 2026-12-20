"""Форматирование выгрузок Excel."""

from io import BytesIO

from import_export.formats.base_formats import XLSX
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


class EquipmentXLSX(XLSX):
    """Формат Excel с настройкой ширины столбцов."""

    def export_data(self, dataset, **kwargs):
        data = super().export_data(dataset, **kwargs)

        workbook = load_workbook(BytesIO(data))
        worksheet = workbook.active

        for index, column in enumerate(worksheet.columns, start=1):
            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            letter = get_column_letter(index)
            worksheet.column_dimensions[letter].width = max(
                12,
                max_length + 4,
            )

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        output = BytesIO()
        workbook.save(output)

        return output.getvalue()
