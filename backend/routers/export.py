from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models import SearchHistory, Product, Review, User
from routers.auth import require_auth
import pandas as pd
from io import BytesIO
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.drawing.fill import PatternFillProperties, ColorChoice

router = APIRouter(prefix="/api/export", tags=["export"])

HEADER_FILL = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name="Calibri", bold=True, size=16, color="0D9488")
SUBTITLE_FONT = Font(name="Calibri", bold=True, size=12, color="334155")
LABEL_FONT = Font(name="Calibri", bold=True, size=11, color="475569")
VALUE_FONT = Font(name="Calibri", size=11, color="1E293B")
INSIGHT_FONT = Font(name="Calibri", size=11, color="0D9488")
SECTION_FILL = PatternFill(start_color="F0FDFA", end_color="F0FDFA", fill_type="solid")
ALT_ROW_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
GREEN_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FEF9C3", end_color="FEF9C3", fill_type="solid")
RED_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin", color="E2E8F0"),
    right=Side(style="thin", color="E2E8F0"),
    top=Side(style="thin", color="E2E8F0"),
    bottom=Side(style="thin", color="E2E8F0"),
)


def _auto_width(ws, min_width=10, max_width=50):
    for col in ws.columns:
        max_len = min_width
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, min(len(str(cell.value)) + 2, max_width))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_len


def _section_header(ws, row, title, col_end=6):
    ws.merge_cells(f"A{row}:{get_column_letter(col_end)}{row}")
    ws[f"A{row}"] = title
    ws[f"A{row}"].font = SUBTITLE_FONT
    ws[f"A{row}"].fill = SECTION_FILL
    for c in range(1, col_end + 1):
        ws.cell(row=row, column=c).fill = SECTION_FILL
        ws.cell(row=row, column=c).border = THIN_BORDER


@router.get("/{search_id}")
def export_excel(
    search_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    search = (
        db.query(SearchHistory)
        .filter(SearchHistory.id == search_id, SearchHistory.user_id == user.id)
        .first()
    )
    if not search:
        raise HTTPException(status_code=404, detail="Riwayat pencarian tidak ditemukan")

    products = db.query(Product).filter(Product.search_id == search_id).all()
    if not products:
        raise HTTPException(status_code=404, detail="Tidak ada data produk")

    all_reviews = []
    for p in products:
        reviews = db.query(Review).filter(Review.product_id == p.id).all()
        for r in reviews:
            all_reviews.append({
                "product_name": p.name,
                "username": r.username,
                "rating": r.rating,
                "comment": r.comment,
                "created_at": r.created_at,
            })

    total_sold = sum(p.sold_count or 0 for p in products)
    total_reviews_count = sum(p.review_count or 0 for p in products)
    prices = [p.price for p in products if p.price and p.price > 0]
    avg_price = sum(prices) // len(prices) if prices else 0
    ratings = [p.rating for p in products if p.rating and p.rating > 0]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    cheapest = min(products, key=lambda p: p.price or float("inf"))
    most_expensive = max(products, key=lambda p: p.price or 0)
    most_sold = max(products, key=lambda p: p.sold_count or 0)
    best_rating = max(products, key=lambda p: p.rating or 0)
    unique_shops = set(p.shop_name for p in products if p.shop_name)

    budget = [p for p in products if (p.price or 0) < 150000]
    mid = [p for p in products if 150000 <= (p.price or 0) <= 500000]
    premium = [p for p in products if (p.price or 0) > 500000]
    total = len(products) or 1

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:

        # ========== SHEET 1: RINGKASAN ANALISIS ==========
        ws1 = writer.book.create_sheet("Ringkasan Analisis", 0)
        ws1.sheet_properties.tabColor = "0D9488"
        ws1.freeze_panes = "A5"

        ws1.merge_cells("A1:F1")
        ws1["A1"] = "LAPORAN ANALISIS PASAR"
        ws1["A1"].font = TITLE_FONT
        ws1["A1"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A2:F2")
        mp_label = search.marketplace or "tokopedia"
        if mp_label == "all":
            mp_label = "Tokopedia + Shopee"
        else:
            mp_label = mp_label.title()
        ws1["A2"] = f'Keyword: "{search.keyword}" | Marketplace: {mp_label}'
        ws1["A2"].font = SUBTITLE_FONT
        ws1["A2"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A3:F3")
        ts = search.created_at.strftime("%d %B %Y %H:%M") if search.created_at else "-"
        ws1["A3"] = f"Dianalisis oleh MarketRadar - {ts}"
        ws1["A3"].font = Font(name="Calibri", size=10, color="94A3B8")
        ws1["A3"].alignment = Alignment(horizontal="center")

        row = 5
        _section_header(ws1, row, "RINGKASAN PASAR")
        row += 1

        topo_count = sum(1 for p in products if (getattr(p, "marketplace", "tokopedia") or "tokopedia") == "tokopedia")
        shopee_count = sum(1 for p in products if (getattr(p, "marketplace", "tokopedia") or "tokopedia") == "shopee")
        summary_items = [
            ("Total Produk", f"{len(products)} produk"),
            ("Rata-rata Harga", f"Rp {avg_price:,}"),
            ("Volume Pasar (Total Terjual)", f"{total_sold:,} unit"),
            ("Top Velocity", search.top_velocity or "N/A"),
            ("Rating Rata-rata", f"{avg_rating:.1f} / 5.0"),
            ("Total Ulasan", f"{total_reviews_count:,}"),
            ("Jumlah Toko", f"{len(unique_shops)} toko"),
        ]
        if topo_count > 0 and shopee_count > 0:
            summary_items.append(("Distribusi Marketplace", f"Tokopedia: {topo_count} | Shopee: {shopee_count}"))
        for label, value in summary_items:
            ws1.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws1.cell(row=row, column=1).border = THIN_BORDER
            ws1.merge_cells(f"B{row}:F{row}")
            ws1.cell(row=row, column=2, value=value).font = VALUE_FONT
            ws1.cell(row=row, column=2).border = THIN_BORDER
            row += 1

        row += 1
        _section_header(ws1, row, "TOP 5 PRODUK TERLARIS")
        row += 1

        top_headers = ["Rank", "Nama Produk", "Terjual", "Harga", "Rating", "Toko"]
        for c, h in enumerate(top_headers, 1):
            cell = ws1.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        top_products = sorted(products, key=lambda p: p.sold_count or 0, reverse=True)[:5]
        for i, p in enumerate(top_products, 1):
            ws1.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws1.cell(row=row, column=1).alignment = Alignment(horizontal="center")
            ws1.cell(row=row, column=2, value=(p.name or "")[:60]).font = VALUE_FONT
            ws1.cell(row=row, column=3, value=p.sold_count or 0).font = VALUE_FONT
            ws1.cell(row=row, column=3).number_format = "#,##0"
            ws1.cell(row=row, column=4, value=p.price or 0).font = Font(name="Calibri", size=11, bold=True, color="0D9488")
            ws1.cell(row=row, column=4).number_format = "#,##0"
            ws1.cell(row=row, column=5, value=p.rating or 0).font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws1.cell(row=row, column=5).number_format = "0.0"
            ws1.cell(row=row, column=6, value=p.shop_name or "").font = VALUE_FONT
            for c in range(1, 7):
                ws1.cell(row=row, column=c).border = THIN_BORDER
                if i % 2 == 0:
                    ws1.cell(row=row, column=c).fill = ALT_ROW_FILL
            row += 1

        # Bar Chart: Top 5 Produk Terlaris
        chart_data_row = row + 1
        ws1.cell(row=chart_data_row, column=1, value="Produk")
        ws1.cell(row=chart_data_row, column=2, value="Terjual")
        for i, p in enumerate(top_products):
            ws1.cell(row=chart_data_row + 1 + i, column=1, value=(p.name or "")[:30])
            ws1.cell(row=chart_data_row + 1 + i, column=2, value=p.sold_count or 0)

        chart1 = BarChart()
        chart1.type = "col"
        chart1.style = 10
        chart1.title = "Top 5 Produk Terlaris"
        chart1.y_axis.title = "Jumlah Terjual"
        chart1.x_axis.title = "Produk"
        chart1.width = 22
        chart1.height = 13
        data_ref = Reference(ws1, min_col=2, min_row=chart_data_row, max_row=chart_data_row + len(top_products))
        cats_ref = Reference(ws1, min_col=1, min_row=chart_data_row + 1, max_row=chart_data_row + len(top_products))
        chart1.add_data(data_ref, titles_from_data=True)
        chart1.set_categories(cats_ref)
        chart1.shape = 4
        s = chart1.series[0]
        s.graphicalProperties.solidFill = "0D9488"
        ws1.add_chart(chart1, f"A{chart_data_row + len(top_products) + 2}")

        row = chart_data_row + len(top_products) + 18
        _section_header(ws1, row, "DISTRIBUSI HARGA")
        row += 1

        for label, group in [("Budget (< Rp 150.000)", budget), ("Mid-Range (Rp 150rb - 500rb)", mid), ("Premium (> Rp 500.000)", premium)]:
            ws1.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws1.cell(row=row, column=1).border = THIN_BORDER
            ws1.cell(row=row, column=2, value=f"{len(group)} produk").font = VALUE_FONT
            ws1.cell(row=row, column=2).border = THIN_BORDER
            pct = f"{len(group)/total*100:.0f}%"
            ws1.cell(row=row, column=3, value=pct).font = INSIGHT_FONT
            ws1.cell(row=row, column=3).border = THIN_BORDER
            avg_seg = sum(p.price or 0 for p in group) // len(group) if group else 0
            ws1.cell(row=row, column=4, value=f"Rp {avg_seg:,}").font = VALUE_FONT
            ws1.cell(row=row, column=4).border = THIN_BORDER
            row += 1

        # Pie Chart: Distribusi Harga
        pie_data_row = row + 1
        ws1.cell(row=pie_data_row, column=1, value="Segmen")
        ws1.cell(row=pie_data_row, column=2, value="Jumlah")
        ws1.cell(row=pie_data_row + 1, column=1, value="Budget")
        ws1.cell(row=pie_data_row + 1, column=2, value=len(budget))
        ws1.cell(row=pie_data_row + 2, column=1, value="Mid-Range")
        ws1.cell(row=pie_data_row + 2, column=2, value=len(mid))
        ws1.cell(row=pie_data_row + 3, column=1, value="Premium")
        ws1.cell(row=pie_data_row + 3, column=2, value=len(premium))

        chart2 = PieChart()
        chart2.title = "Distribusi Segmen Harga"
        chart2.width = 18
        chart2.height = 13
        pie_data = Reference(ws1, min_col=2, min_row=pie_data_row, max_row=pie_data_row + 3)
        pie_cats = Reference(ws1, min_col=1, min_row=pie_data_row + 1, max_row=pie_data_row + 3)
        chart2.add_data(pie_data, titles_from_data=True)
        chart2.set_categories(pie_cats)
        chart2.dataLabels = DataLabelList()
        chart2.dataLabels.showPercent = True
        chart2.dataLabels.showVal = True
        chart2.dataLabels.showCatName = True

        colors = ["22C55E", "F59E0B", "EF4444"]
        for i, color in enumerate(colors):
            pt = DataPoint(idx=i)
            pt.graphicalProperties.solidFill = color
            chart2.series[0].data_points.append(pt)

        ws1.add_chart(chart2, f"A{pie_data_row + 5}")

        row = pie_data_row + 22
        _section_header(ws1, row, "INSIGHT & REKOMENDASI")
        row += 1

        dominant = "Mid-Range" if len(mid) >= len(budget) and len(mid) >= len(premium) else ("Budget" if len(budget) >= len(premium) else "Premium")
        best_value = min(products, key=lambda p: (p.price or 0) / max(p.sold_count or 1, 1))

        insights = [
            f"Harga termurah: {(cheapest.name or '')[:50]} (Rp {(cheapest.price or 0):,})",
            f"Harga termahal: {(most_expensive.name or '')[:50]} (Rp {(most_expensive.price or 0):,})",
            f"Produk terlaris: {(most_sold.name or '')[:50]} ({most_sold.sold_count or 0} terjual)",
            f"Rating tertinggi: {best_rating.rating or 0} ({sum(1 for p in products if (p.rating or 0) >= 4.5)} dari {len(products)} produk rating >= 4.5)",
            f"Segment dominan: {dominant} ({max(len(budget), len(mid), len(premium))} produk)",
            f"Best value: {(best_value.name or '')[:50]} - Rp {(best_value.price or 0):,} dengan {best_value.sold_count or 0} terjual",
            f"Kompetisi: {len(unique_shops)} toko berbeda",
        ]
        for insight in insights:
            ws1.cell(row=row, column=1, value=f"  {insight}").font = INSIGHT_FONT
            ws1.merge_cells(f"A{row}:F{row}")
            for c in range(1, 7):
                ws1.cell(row=row, column=c).border = THIN_BORDER
            row += 1

        ws1.column_dimensions["A"].width = 35
        ws1.column_dimensions["B"].width = 40
        ws1.column_dimensions["C"].width = 18
        ws1.column_dimensions["D"].width = 18
        ws1.column_dimensions["E"].width = 15
        ws1.column_dimensions["F"].width = 25

        # ========== SHEET 2: DATA PRODUK ==========
        ws2 = writer.book.create_sheet("Data Produk", 1)
        ws2.sheet_properties.tabColor = "059669"
        ws2.freeze_panes = "A2"

        headers = ["No", "Nama Produk", "Marketplace", "Harga", "Terjual", "Rating", "Ulasan", "Toko", "Velocity", "URL Produk"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws2.cell(row=1, column=col_idx, value=header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = THIN_BORDER

        ws2.row_dimensions[1].height = 30
        ws2.auto_filter.ref = f"A1:{get_column_letter(len(headers))}1"

        sorted_products = sorted(products, key=lambda p: p.sold_count or 0, reverse=True)
        for idx, p in enumerate(sorted_products, 1):
            row = idx + 1
            is_alt = idx % 2 == 0

            ws2.cell(row=row, column=1, value=idx).font = VALUE_FONT
            ws2.cell(row=row, column=1).alignment = Alignment(horizontal="center")

            ws2.cell(row=row, column=2, value=(p.name or "")[:100]).font = VALUE_FONT

            mp_val = getattr(p, "marketplace", "tokopedia") or "tokopedia"
            ws2.cell(row=row, column=3, value=mp_val.title()).font = Font(name="Calibri", size=10, bold=True, color="0D9488" if mp_val == "tokopedia" else "EE4D2D")

            price_cell = ws2.cell(row=row, column=4, value=p.price or 0)
            price_cell.font = Font(name="Calibri", size=11, bold=True, color="0D9488")
            price_cell.number_format = "#,##0"

            ws2.cell(row=row, column=5, value=p.sold_count or 0).font = VALUE_FONT
            ws2.cell(row=row, column=5).number_format = "#,##0"

            rating_cell = ws2.cell(row=row, column=6, value=p.rating or 0)
            rating_cell.font = VALUE_FONT
            rating_cell.number_format = "0.0"
            if (p.rating or 0) >= 4.5:
                rating_cell.fill = GREEN_FILL
            elif (p.rating or 0) >= 4.0:
                rating_cell.fill = YELLOW_FILL
            elif (p.rating or 0) > 0:
                rating_cell.fill = RED_FILL

            ws2.cell(row=row, column=7, value=p.review_count or 0).font = VALUE_FONT
            ws2.cell(row=row, column=8, value=p.shop_name or "").font = VALUE_FONT
            ws2.cell(row=row, column=9, value=p.velocity or "").font = VALUE_FONT

            if p.shopee_url:
                url_cell = ws2.cell(row=row, column=10, value="Lihat Produk")
                url_cell.font = Font(name="Calibri", size=11, color="0D9488", underline="single")
                url_cell.hyperlink = p.shopee_url

            if is_alt:
                for c in range(1, len(headers) + 1):
                    if ws2.cell(row=row, column=c).fill == PatternFill():
                        ws2.cell(row=row, column=c).fill = ALT_ROW_FILL

            for c in range(1, len(headers) + 1):
                ws2.cell(row=row, column=c).border = THIN_BORDER

        col_widths = [5, 45, 14, 15, 12, 10, 10, 25, 15, 15]
        for i, w in enumerate(col_widths, 1):
            ws2.column_dimensions[get_column_letter(i)].width = w

        # Bar Chart: Harga vs Terjual
        if len(sorted_products) > 0:
            chart_data_start = len(sorted_products) + 4
            ws2.cell(row=chart_data_start, column=1, value="Produk")
            ws2.cell(row=chart_data_start, column=2, value="Harga")
            ws2.cell(row=chart_data_start, column=3, value="Terjual")
            top_n = sorted_products[:10]
            for i, p in enumerate(top_n):
                ws2.cell(row=chart_data_start + 1 + i, column=1, value=(p.name or "")[:25])
                ws2.cell(row=chart_data_start + 1 + i, column=2, value=p.price or 0)
                ws2.cell(row=chart_data_start + 1 + i, column=3, value=p.sold_count or 0)

            chart3 = BarChart()
            chart3.type = "col"
            chart3.style = 10
            chart3.title = "Harga vs Terjual (Top 10)"
            chart3.y_axis.title = "Nilai"
            chart3.width = 28
            chart3.height = 14
            d1 = Reference(ws2, min_col=2, min_row=chart_data_start, max_col=3, max_row=chart_data_start + len(top_n))
            c1 = Reference(ws2, min_col=1, min_row=chart_data_start + 1, max_row=chart_data_start + len(top_n))
            chart3.add_data(d1, titles_from_data=True)
            chart3.set_categories(c1)
            chart3.series[0].graphicalProperties.solidFill = "0D9488"
            chart3.series[1].graphicalProperties.solidFill = "F59E0B"
            ws2.add_chart(chart3, f"A{chart_data_start + len(top_n) + 2}")

        # ========== SHEET 3: ANALISIS & RANKING ==========
        ws3 = writer.book.create_sheet("Analisis & Ranking", 2)
        ws3.sheet_properties.tabColor = "0891B2"
        ws3.freeze_panes = "A4"

        ws3.merge_cells("A1:F1")
        ws3["A1"] = f'ANALISIS PASAR - "{search.keyword}"'
        ws3["A1"].font = TITLE_FONT
        ws3["A1"].alignment = Alignment(horizontal="center")

        ws3.merge_cells("A2:F2")
        ws3["A2"] = "Dianalisis oleh MarketRadar Platform Intelijen Pasar"
        ws3["A2"].font = Font(name="Calibri", size=10, color="94A3B8")
        ws3["A2"].alignment = Alignment(horizontal="center")

        row = 4
        _section_header(ws3, row, "RANKING BERDASARKAN HARGA (TERMURAH -> TERMAHAL)")
        row += 1

        rank_headers = ["Rank", "Nama Produk", "Harga", "Terjual", "Rating", "Keterangan"]
        for c, h in enumerate(rank_headers, 1):
            cell = ws3.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        by_price = sorted(products, key=lambda p: p.price or float("inf"))
        for i, p in enumerate(by_price, 1):
            label = "Termurah" if i == 1 else ("Termahal" if i == len(by_price) else "")
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=1).alignment = Alignment(horizontal="center")
            ws3.cell(row=row, column=2, value=(p.name or "")[:55]).font = VALUE_FONT
            ws3.cell(row=row, column=3, value=p.price or 0).font = Font(name="Calibri", size=11, bold=True, color="0D9488")
            ws3.cell(row=row, column=3).number_format = "#,##0"
            ws3.cell(row=row, column=4, value=p.sold_count or 0).font = VALUE_FONT
            ws3.cell(row=row, column=4).number_format = "#,##0"
            ws3.cell(row=row, column=5, value=p.rating or 0).font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws3.cell(row=row, column=5).number_format = "0.0"
            if label:
                ws3.cell(row=row, column=6, value=label).font = Font(name="Calibri", size=10, bold=True, color="0D9488")
            for c in range(1, 7):
                ws3.cell(row=row, column=c).border = THIN_BORDER
                if i % 2 == 0:
                    ws3.cell(row=row, column=c).fill = ALT_ROW_FILL
            row += 1

        row += 1
        _section_header(ws3, row, "RANKING BERDASARKAN PENJUALAN (TERLARIS)")
        row += 1

        for c, h in enumerate(["Rank", "Nama Produk", "Terjual", "Harga", "Rating", "Toko"], 1):
            cell = ws3.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        by_sold = sorted(products, key=lambda p: p.sold_count or 0, reverse=True)
        for i, p in enumerate(by_sold, 1):
            medal = "Gold" if i == 1 else ("Silver" if i == 2 else ("Bronze" if i == 3 else ""))
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=1).alignment = Alignment(horizontal="center")
            ws3.cell(row=row, column=2, value=(p.name or "")[:55]).font = VALUE_FONT
            ws3.cell(row=row, column=3, value=p.sold_count or 0).font = Font(name="Calibri", size=11, bold=True, color="059669")
            ws3.cell(row=row, column=3).number_format = "#,##0"
            ws3.cell(row=row, column=4, value=p.price or 0).font = VALUE_FONT
            ws3.cell(row=row, column=4).number_format = "#,##0"
            ws3.cell(row=row, column=5, value=p.rating or 0).font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws3.cell(row=row, column=5).number_format = "0.0"
            ws3.cell(row=row, column=6, value=p.shop_name or "").font = VALUE_FONT
            if medal:
                ws3.cell(row=row, column=6).font = Font(name="Calibri", size=10, bold=True, color="0D9488")
            for c in range(1, 7):
                ws3.cell(row=row, column=c).border = THIN_BORDER
                if i % 2 == 0:
                    ws3.cell(row=row, column=c).fill = ALT_ROW_FILL
            row += 1

        row += 1
        _section_header(ws3, row, "RANKING BERDASARKAN RATING (TOP 10)")
        row += 1

        for c, h in enumerate(["Rank", "Nama Produk", "Rating", "Ulasan", "Terjual", "Harga"], 1):
            cell = ws3.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        by_rating = sorted(products, key=lambda p: (p.rating or 0, p.review_count or 0), reverse=True)
        for i, p in enumerate(by_rating[:10], 1):
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=1).alignment = Alignment(horizontal="center")
            ws3.cell(row=row, column=2, value=(p.name or "")[:55]).font = VALUE_FONT
            ws3.cell(row=row, column=3, value=p.rating or 0).font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws3.cell(row=row, column=3).number_format = "0.0"
            ws3.cell(row=row, column=4, value=p.review_count or 0).font = VALUE_FONT
            ws3.cell(row=row, column=5, value=p.sold_count or 0).font = VALUE_FONT
            ws3.cell(row=row, column=5).number_format = "#,##0"
            ws3.cell(row=row, column=6, value=p.price or 0).font = VALUE_FONT
            ws3.cell(row=row, column=6).number_format = "#,##0"
            for c in range(1, 7):
                ws3.cell(row=row, column=c).border = THIN_BORDER
                if i % 2 == 0:
                    ws3.cell(row=row, column=c).fill = ALT_ROW_FILL
            row += 1

        # Bar Chart: Rating Distribution
        rating_groups = {"5.0": 0, "4.5-4.9": 0, "4.0-4.4": 0, "3.5-3.9": 0, "< 3.5": 0}
        for p in products:
            r = p.rating or 0
            if r >= 5.0:
                rating_groups["5.0"] += 1
            elif r >= 4.5:
                rating_groups["4.5-4.9"] += 1
            elif r >= 4.0:
                rating_groups["4.0-4.4"] += 1
            elif r >= 3.5:
                rating_groups["3.5-3.9"] += 1
            else:
                rating_groups["< 3.5"] += 1

        row += 1
        _section_header(ws3, row, "DISTRIBUSI RATING")
        row += 1

        for c, h in enumerate(["Range Rating", "Jumlah Produk", "Persentase"], 1):
            cell = ws3.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        rating_colors = ["22C55E", "4ADE80", "FBBF24", "F97316", "EF4444"]
        for i, (label, count) in enumerate(rating_groups.items()):
            ws3.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws3.cell(row=row, column=1).border = THIN_BORDER
            ws3.cell(row=row, column=2, value=count).font = VALUE_FONT
            ws3.cell(row=row, column=2).border = THIN_BORDER
            ws3.cell(row=row, column=2).alignment = Alignment(horizontal="center")
            pct = f"{count/total*100:.0f}%" if total > 0 else "0%"
            ws3.cell(row=row, column=3, value=pct).font = INSIGHT_FONT
            ws3.cell(row=row, column=3).border = THIN_BORDER
            ws3.cell(row=row, column=3).alignment = Alignment(horizontal="center")
            row += 1

        bar_chart_row = row + 1
        ws3.cell(row=bar_chart_row, column=1, value="Range")
        ws3.cell(row=bar_chart_row, column=2, value="Jumlah")
        for i, (label, count) in enumerate(rating_groups.items()):
            ws3.cell(row=bar_chart_row + 1 + i, column=1, value=label)
            ws3.cell(row=bar_chart_row + 1 + i, column=2, value=count)

        chart4 = BarChart()
        chart4.type = "col"
        chart4.style = 10
        chart4.title = "Distribusi Rating Produk"
        chart4.y_axis.title = "Jumlah Produk"
        chart4.width = 20
        chart4.height = 12
        d4 = Reference(ws3, min_col=2, min_row=bar_chart_row, max_row=bar_chart_row + len(rating_groups))
        c4 = Reference(ws3, min_col=1, min_row=bar_chart_row + 1, max_row=bar_chart_row + len(rating_groups))
        chart4.add_data(d4, titles_from_data=True)
        chart4.set_categories(c4)
        s4 = chart4.series[0]
        for i, color in enumerate(rating_colors):
            pt = DataPoint(idx=i)
            pt.graphicalProperties.solidFill = color
            s4.data_points.append(pt)
        ws3.add_chart(chart4, f"A{bar_chart_row + len(rating_groups) + 2}")

        row = bar_chart_row + len(rating_groups) + 20
        _section_header(ws3, row, "REKOMENDASI PASAR")
        row += 1

        recommendations = [
            f"Segment pasar dominan: {dominant} ({max(len(budget), len(mid), len(premium))} dari {len(products)} produk)",
            f"Best value: {(best_value.name or '')[:50]} - harga Rp {(best_value.price or 0):,} dengan {best_value.sold_count or 0} terjual",
            f"Peluang: {len(budget)} produk budget menunjukkan demand di segmen harga terjangkau",
            f"Kompetisi: {len(unique_shops)} toko berbeda, {'tinggi' if len(unique_shops) > len(products)//2 else 'moderat'}",
            f"Total data: {len(products)} produk, {total_reviews_count} ulasan dari {len(unique_shops)} toko",
        ]
        for rec in recommendations:
            ws3.cell(row=row, column=1, value=f"  {rec}").font = INSIGHT_FONT
            ws3.merge_cells(f"A{row}:F{row}")
            for c in range(1, 7):
                ws3.cell(row=row, column=c).border = THIN_BORDER
            row += 1

        for c in range(1, 7):
            ws3.column_dimensions[get_column_letter(c)].width = 25

        # ========== SHEET 4: ULASAN PRODUK ==========
        if all_reviews:
            ws4 = writer.book.create_sheet("Ulasan Produk", 3)
            ws4.sheet_properties.tabColor = "D97706"
            ws4.freeze_panes = "A2"

            review_headers = ["No", "Produk", "Username", "Rating", "Komentar", "Tanggal"]
            for col_idx, header in enumerate(review_headers, 1):
                cell = ws4.cell(row=1, column=col_idx, value=header)
                cell.font = HEADER_FONT
                cell.fill = HEADER_FILL
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = THIN_BORDER

            ws4.row_dimensions[1].height = 30
            ws4.auto_filter.ref = f"A1:{get_column_letter(len(review_headers))}1"

            for idx, r in enumerate(all_reviews, 1):
                row = idx + 1
                ws4.cell(row=row, column=1, value=idx).font = VALUE_FONT
                ws4.cell(row=row, column=1).alignment = Alignment(horizontal="center")
                ws4.cell(row=row, column=2, value=(r["product_name"] or "")[:60]).font = VALUE_FONT
                ws4.cell(row=row, column=3, value=r["username"] or "Anonymous").font = VALUE_FONT

                rating_cell = ws4.cell(row=row, column=4, value=r["rating"] or 0)
                rating_cell.font = Font(name="Calibri", size=11, bold=True, color="D97706")
                rating_cell.number_format = "0.0"
                if (r["rating"] or 0) >= 4.5:
                    rating_cell.fill = GREEN_FILL
                elif (r["rating"] or 0) >= 4.0:
                    rating_cell.fill = YELLOW_FILL
                elif (r["rating"] or 0) > 0:
                    rating_cell.fill = RED_FILL

                ws4.cell(row=row, column=5, value=(r["comment"] or "")[:200]).font = Font(name="Calibri", size=10, color="475569")
                ws4.cell(row=row, column=5).alignment = Alignment(wrap_text=True)

                if r["created_at"]:
                    ws4.cell(row=row, column=6, value=r["created_at"].strftime("%d %b %Y %H:%M")).font = VALUE_FONT

                if idx % 2 == 0:
                    for c in range(1, len(review_headers) + 1):
                        ws4.cell(row=row, column=c).fill = ALT_ROW_FILL

                for c in range(1, len(review_headers) + 1):
                    ws4.cell(row=row, column=c).border = THIN_BORDER

            review_col_widths = [5, 45, 20, 10, 60, 18]
            for i, w in enumerate(review_col_widths, 1):
                ws4.column_dimensions[get_column_letter(i)].width = w

    if "Sheet" in writer.book.sheetnames:
        del writer.book["Sheet"]

    buffer.seek(0)
    import re
    safe_kw = re.sub(r"[^A-Za-z0-9_-]+", "_", search.keyword or "export").strip("_") or "export"
    filename = f"MarketRadar_{safe_kw[:60]}.xlsx"

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
