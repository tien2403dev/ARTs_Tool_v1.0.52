from io import BytesIO
from openpyxl import Workbook
from openpyxl.drawing.image import Image


class ExcelChartExporter:

    def __init__(self, filename):
        self.filename = filename
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Report"
        self.row = 1

    def add_chart(self, chart):
        title = getattr(chart, "export_title", "No Title")

        # ===== TITLE =====
        self.ws.cell(row=self.row, column=1, value=title)

        # 🔥 tạo khoảng trống giữa title và image
        self.row += 2

        buf = BytesIO()

        chart.figure.canvas.draw()

        chart.figure.savefig(
            buf,
            format="png",
            dpi=160,  # 🔥 giảm độ lớn
            bbox_inches=None  # 🔥 QUAN TRỌNG: bỏ tight để tránh crop rối
        )

        buf.seek(0)

        img = Image(buf)

        # 🔥 scale nhỏ hơn nữa để tránh tràn
        img.width = img.width * 0.65
        img.height = img.height * 0.65

        # ===== INSERT IMAGE =====
        anchor_cell = f"A{self.row}"
        self.ws.add_image(img, anchor_cell)

        # ===== FIX ROW HEIGHT (QUAN TRỌNG NHẤT) =====
        self.ws.row_dimensions[self.row].height = 15
        self.ws.row_dimensions[self.row + 1].height = 15

        # ===== spacing giữa chart =====
        self.row += 28

    def save(self):
        self.wb.save(self.filename)