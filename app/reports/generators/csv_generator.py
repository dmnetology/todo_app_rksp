# CSV с BOM (кодировка кириллицы — слайд 17).
import csv
from io import StringIO
from typing import Any


def generate_csv(rows: list[dict[str, Any]], headers: list[str]) -> str:
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    output.seek(0)
    return "﻿" + output.getvalue()   # BOM первым байтом
