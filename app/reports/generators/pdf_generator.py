# HTML → PDF (слайд 14).
from jinja2 import Environment, FileSystemLoader
from io import BytesIO
from typing import Any

from app.core.exceptions import BusinessError

# WeasyPrint требует системных библиотек GTK (слайд 3): на Windows —
# GTK-пакет. Если библиотек нет (машина без GTK), импорт отказа не
# роняет приложение: PDF-эндпоинт вернёт сообщение об отказе генерации
# (чек работы №11: «отказ генерации — сообщение без stack trace»).
try:
    from weasyprint import HTML
except (ImportError, OSError) as _weasyprint_error:
    HTML = None
    _import_error = _weasyprint_error


class PDFGenerator:
    def __init__(self, templates_dir: str = "app/reports/templates"):
        self.env = Environment(loader=FileSystemLoader(templates_dir))

    def generate_from_template(self, template_name: str, context: dict[str, Any]) -> BytesIO:
        if HTML is None:
            raise BusinessError(
                "PDF generator unavailable: WeasyPrint system libraries (GTK) are not installed"
            )
        template = self.env.get_template(template_name)
        html_content = template.render(**context)
        pdf_bytes = HTML(string=html_content).write_pdf()
        output = BytesIO(pdf_bytes)
        output.seek(0)
        return output
