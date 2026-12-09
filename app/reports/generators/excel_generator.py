# xlsxwriter с форматированием (слайд 11).
import xlsxwriter
from io import BytesIO
from typing import Any


def generate_excel(
    rows: list[dict[str, Any]], headers: list[str], sheet_name: str
) -> BytesIO:
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet(sheet_name)

    header_format = workbook.add_format(
        {"bold": True, "bg_color": "#D9E1F2", "border": 1, "align": "center"}
    )
    integer_format = workbook.add_format({"num_format": "#,##0"})
    decimal_format = workbook.add_format({"num_format": "#,##0.00"})

    for column, header in enumerate(headers):
        worksheet.write(0, column, header, header_format)

    for row_index, row in enumerate(rows, start=1):
        for column, header in enumerate(headers):
            value = row.get(header, "")
            if isinstance(value, float):
                worksheet.write(row_index, column, value, decimal_format)
            elif isinstance(value, int):
                worksheet.write(row_index, column, value, integer_format)
            else:
                worksheet.write(row_index, column, value)

    # Автоширина колонок по содержимому.
    for column, header in enumerate(headers):
        width = max([len(str(header))] + [len(str(r.get(header, ""))) for r in rows]) + 2
        worksheet.set_column(column, column, width)

    workbook.close()
    output.seek(0)
    return output
