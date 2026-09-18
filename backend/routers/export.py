from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models import SearchHistory, Product, User
from routers.auth import require_auth
import pandas as pd
from io import BytesIO
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter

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


def _apply_border(ws, row_start, row_end, col_end):
    for row in ws.iter_rows(min_row=row_start, max_row=row_end, min_col=1, max_col=col_end):
        for cell in row:
            cell.border = THIN_BORDER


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

    total_sold = sum(p.sold_count for p in products)
    avg_price = sum(p.price for p in products) // len(products) if products else 0
    avg_rating = sum(p.rating for p in products) / len(products) if products else 0
    total_reviews = sum(p.review_count for p in products)
    cheapest = min(products, key=lambda p: p.price)
    most_sold = max(products, key=lambda p: p.sold_count)
    best_rating = max(products, key=lambda p: p.rating)

    budget = [p for p in products if p.price < 150000]
    mid = [p for p in products if 150000 <= p.price <= 500000]
    premium = [p for p in products if p.price > 500000]

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:

        # ========== SHEET 1: RINGKASAN ANALISIS ==========
        ws1 = writer.book.create_sheet("Ringkasan Analisis", 0)
        ws1.sheet_properties.tabColor = "0D9488"

        ws1.merge_cells("A1:F1")
        ws1["A1"] = f"LAPORAN ANALISIS PASAR"
        ws1["A1"].font = TITLE_FONT
        ws1["A1"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A2:F2")
        ws1["A2"] = f'Keyword: "{search.keyword}"'
        ws1["A2"].font = SUBTITLE_FONT
        ws1["A2"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A3:F3")
        ws1["A3"] = f'Dihasilkan oleh MarketRadar - {search.created_at.strftime("%d %B %Y %H:%M")}'
        ws1["A3"].font = Font(name="Calibri", size=10, color="94A3B8")
        ws1["A3"].alignment = Alignment(horizontal="center")

        row = 5
        ws1.merge_cells(f"A{row}:F{row}")
        ws1[f"A{row}"] = "RINGKASAN PASAR"
        ws1[f"A{row}"].font = SUBTITLE_FONT
        ws1[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws1.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        summary_items = [
            ("Total Produk", f"{len(products)} produk"),
            ("Rata-rata Harga", f"Rp {avg_price:,}"),
            ("Volume Pasar (Total Terjual)", f"{total_sold:,} unit"),
            ("Top Velocity", search.top_velocity or "N/A"),
            ("Rating Rata-rata", f"{avg_rating:.1f} / 5.0"),
            ("Total Ulasan", f"{total_reviews:,}"),
        ]
        for label, value in summary_items:
            ws1.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws1.cell(row=row, column=2, value=value).font = VALUE_FONT
            ws1.merge_cells(f"B{row}:F{row}")
            row += 1

        row += 1
        ws1.merge_cells(f"A{row}:F{row}")
        ws1[f"A{row}"] = "PRODUK UNGGULAN"
        ws1[f"A{row}"].font = SUBTITLE_FONT
        ws1[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws1.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        top_products = sorted(products, key=lambda p: p.sold_count, reverse=True)[:5]
        for i, p in enumerate(top_products, 1):
            ws1.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws1.cell(row=row, column=2, value=p.name[:60]).font = VALUE_FONT
            ws1.cell(row=row, column=3, value=f"{p.sold_count} terjual").font = VALUE_FONT
            ws1.cell(row=row, column=4, value=f"Rp {p.price:,}").font = VALUE_FONT
            ws1.cell(row=row, column=5, value=f"{p.rating} ★").font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws1.cell(row=row, column=6, value=p.shop_name).font = VALUE_FONT
            row += 1

        row += 1
        ws1.merge_cells(f"A{row}:F{row}")
        ws1[f"A{row}"] = "DISTRIBUSI HARGA"
        ws1[f"A{row}"].font = SUBTITLE_FONT
        ws1[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws1.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        total = len(products) or 1
        dist_items = [
            ("Budget (< Rp 150.000)", len(budget), f"{len(budget)/total*100:.0f}%"),
            ("Mid-Range (Rp 150rb - 500rb)", len(mid), f"{len(mid)/total*100:.0f}%"),
            ("Premium (> Rp 500.000)", len(premium), f"{len(premium)/total*100:.0f}%"),
        ]
        for label, count, pct in dist_items:
            ws1.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws1.cell(row=row, column=2, value=f"{count} produk").font = VALUE_FONT
            ws1.cell(row=row, column=3, value=pct).font = INSIGHT_FONT
            row += 1

        row += 1
        ws1.merge_cells(f"A{row}:F{row}")
        ws1[f"A{row}"] = "INSIGHT & REKOMENDASI"
        ws1[f"A{row}"].font = SUBTITLE_FONT
        ws1[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws1.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        insights = [
            f"Harga termurah: {cheapest.name[:50]} (Rp {cheapest.price:,})",
            f"Harga termahal: {max(products, key=lambda p: p.price).name[:50]} (Rp {max(p.price for p in products):,})",
            f"Produk terlaris: {most_sold.name[:50]} ({most_sold.sold_count} terjual)",
            f"Rating tertinggi: {best_rating.rating} ({sum(1 for p in products if p.rating >= 4.5)} dari {len(products)} produk rating ≥ 4.5)",
            f"Segment dominan: {'Mid-Range' if len(mid) >= len(budget) and len(mid) >= len(premium) else 'Budget' if len(budget) >= len(premium) else 'Premium'} ({max(len(budget), len(mid), len(premium))} produk)",
        ]
        for insight in insights:
            ws1.cell(row=row, column=1, value=f"• {insight}").font = INSIGHT_FONT
            ws1.merge_cells(f"A{row}:F{row}")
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

        headers = ["No", "Nama Produk", "Harga", "Terjual", "Rating", "Ulasan", "Toko", "Velocity", "Deskripsi", "URL Produk"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws2.cell(row=1, column=col_idx, value=header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = THIN_BORDER

        ws2.row_dimensions[1].height = 30
        ws2.auto_filter.ref = f"A1:{get_column_letter(len(headers))}1"

        sorted_products = sorted(products, key=lambda p: p.sold_count, reverse=True)
        for idx, p in enumerate(sorted_products, 1):
            row = idx + 1
            is_alt = idx % 2 == 0

            ws2.cell(row=row, column=1, value=idx).font = VALUE_FONT
            ws2.cell(row=row, column=1).alignment = Alignment(horizontal="center")

            ws2.cell(row=row, column=2, value=p.name[:100]).font = VALUE_FONT

            price_cell = ws2.cell(row=row, column=3, value=p.price)
            price_cell.font = Font(name="Calibri", size=11, bold=True, color="0D9488")
            price_cell.number_format = '#,##0'

            ws2.cell(row=row, column=4, value=p.sold_count).font = VALUE_FONT
            ws2.cell(row=row, column=4).number_format = '#,##0'

            rating_cell = ws2.cell(row=row, column=5, value=p.rating)
            rating_cell.font = VALUE_FONT
            rating_cell.number_format = '0.0'
            if p.rating >= 4.5:
                rating_cell.fill = GREEN_FILL
            elif p.rating >= 4.0:
                rating_cell.fill = YELLOW_FILL
            else:
                rating_cell.fill = RED_FILL

            ws2.cell(row=row, column=6, value=p.review_count).font = VALUE_FONT
            ws2.cell(row=row, column=7, value=p.shop_name).font = VALUE_FONT
            ws2.cell(row=row, column=8, value=p.velocity).font = VALUE_FONT

            desc = (p.description or "")[:120]
            ws2.cell(row=row, column=9, value=desc).font = Font(name="Calibri", size=10, color="64748B")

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

        col_widths = [5, 45, 15, 12, 10, 10, 25, 15, 40, 15]
        for i, w in enumerate(col_widths, 1):
            ws2.column_dimensions[get_column_letter(i)].width = w

        # ========== SHEET 3: ANALISIS & INSIGHT ==========
        ws3 = writer.book.create_sheet("Analisis & Insight", 2)
        ws3.sheet_properties.tabColor = "0891B2"

        ws3.merge_cells("A1:F1")
        ws3["A1"] = f"ANALISIS PASAR - \"{search.keyword}\""
        ws3["A1"].font = TITLE_FONT
        ws3["A1"].alignment = Alignment(horizontal="center")

        ws3.merge_cells("A2:F2")
        ws3["A2"] = "Dianalisis oleh MarketRadar Platform Intelijen Pasar"
        ws3["A2"].font = Font(name="Calibri", size=10, color="94A3B8")
        ws3["A2"].alignment = Alignment(horizontal="center")

        row = 4
        ws3.merge_cells(f"A{row}:F{row}")
        ws3[f"A{row}"] = "RANKING BERDASARKAN HARGA (TERMURAH → TERMAHAL)"
        ws3[f"A{row}"].font = SUBTITLE_FONT
        ws3[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws3.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        by_price = sorted(products, key=lambda p: p.price)
        for i, p in enumerate(by_price, 1):
            label = "Termurah" if i == 1 else ("Termahal" if i == len(by_price) else "")
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=2, value=p.name[:55]).font = VALUE_FONT
            price_c = ws3.cell(row=row, column=3, value=f"Rp {p.price:,}")
            price_c.font = Font(name="Calibri", size=11, bold=True, color="0D9488")
            ws3.cell(row=row, column=4, value=f"{p.sold_count} terjual").font = VALUE_FONT
            ws3.cell(row=row, column=5, value=f"{p.rating} ★").font = Font(name="Calibri", size=11, bold=True, color="D97706")
            if label:
                ws3.cell(row=row, column=6, value=label).font = Font(name="Calibri", size=10, bold=True, color="0D9488")
            row += 1

        row += 1
        ws3.merge_cells(f"A{row}:F{row}")
        ws3[f"A{row}"] = "RANKING BERDASARKAN PENJUALAN (TERLARIS)"
        ws3[f"A{row}"].font = SUBTITLE_FONT
        ws3[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws3.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        by_sold = sorted(products, key=lambda p: p.sold_count, reverse=True)
        for i, p in enumerate(by_sold, 1):
            medal = "🥇" if i == 1 else ("🥈" if i == 2 else ("🥉" if i == 3 else ""))
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=2, value=p.name[:55]).font = VALUE_FONT
            ws3.cell(row=row, column=3, value=f"{p.sold_count} unit").font = Font(name="Calibri", size=11, bold=True, color="059669")
            ws3.cell(row=row, column=4, value=f"Rp {p.price:,}").font = VALUE_FONT
            ws3.cell(row=row, column=5, value=f"{p.rating} ★").font = Font(name="Calibri", size=11, bold=True, color="D97706")
            if medal:
                ws3.cell(row=row, column=6, value=medal).font = Font(size=12)
            row += 1

        row += 1
        ws3.merge_cells(f"A{row}:F{row}")
        ws3[f"A{row}"] = "RANKING BERDASARKAN RATING"
        ws3[f"A{row}"].font = SUBTITLE_FONT
        ws3[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws3.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        by_rating = sorted(products, key=lambda p: (p.rating, p.review_count), reverse=True)
        for i, p in enumerate(by_rating[:10], 1):
            ws3.cell(row=row, column=1, value=f"#{i}").font = INSIGHT_FONT
            ws3.cell(row=row, column=2, value=p.name[:55]).font = VALUE_FONT
            ws3.cell(row=row, column=3, value=f"{p.rating} ★").font = Font(name="Calibri", size=11, bold=True, color="D97706")
            ws3.cell(row=row, column=4, value=f"{p.review_count} ulasan").font = VALUE_FONT
            ws3.cell(row=row, column=5, value=f"{p.sold_count} terjual").font = VALUE_FONT
            ws3.cell(row=row, column=6, value=f"Rp {p.price:,}").font = VALUE_FONT
            row += 1

        row += 1
        ws3.merge_cells(f"A{row}:F{row}")
        ws3[f"A{row}"] = "DISTRIBUSI HARGA"
        ws3[f"A{row}"].font = SUBTITLE_FONT
        ws3[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws3.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        ws3.cell(row=row, column=1, value="Segmen").font = HEADER_FONT
        ws3.cell(row=row, column=1).fill = HEADER_FILL
        ws3.cell(row=row, column=2, value="Jumlah").font = HEADER_FONT
        ws3.cell(row=row, column=2).fill = HEADER_FILL
        ws3.cell(row=row, column=3, value="Persentase").font = HEADER_FONT
        ws3.cell(row=row, column=3).fill = HEADER_FILL
        ws3.cell(row=row, column=4, value="Harga Rata-rata").font = HEADER_FONT
        ws3.cell(row=row, column=4).fill = HEADER_FILL
        row += 1

        for label, group in [("Budget (< 150rb)", budget), ("Mid-Range (150rb-500rb)", mid), ("Premium (> 500rb)", premium)]:
            ws3.cell(row=row, column=1, value=label).font = VALUE_FONT
            ws3.cell(row=row, column=2, value=f"{len(group)} produk").font = VALUE_FONT
            ws3.cell(row=row, column=3, value=f"{len(group)/total*100:.0f}%").font = INSIGHT_FONT
            avg_seg = sum(p.price for p in group) // len(group) if group else 0
            ws3.cell(row=row, column=4, value=f"Rp {avg_seg:,}").font = VALUE_FONT
            row += 1

        row += 1
        ws3.merge_cells(f"A{row}:F{row}")
        ws3[f"A{row}"] = "REKOMENDASI PASAR"
        ws3[f"A{row}"].font = SUBTITLE_FONT
        ws3[f"A{row}"].fill = SECTION_FILL
        for c in range(1, 7):
            ws3.cell(row=row, column=c).fill = SECTION_FILL
        row += 1

        best_value = min(products, key=lambda p: p.price / max(p.sold_count, 1))
        dominant = "Mid-Range" if len(mid) >= len(budget) and len(mid) >= len(premium) else ("Budget" if len(budget) >= len(premium) else "Premium")

        recommendations = [
            f"Segment pasar dominan: {dominant} ({max(len(budget), len(mid), len(premium))} dari {len(products)} produk)",
            f"Best value: {best_value.name[:50]} - harga Rp {best_value.price:,} dengan {best_value.sold_count} terjual",
            f"Peluang: {len(budget)} produk budget menunjukkan demand di segmen harga terjangkau",
            f"Kompetisi: {len(set(p.shop_name for p in products))} toko berbeda, {'tinggi' if len(set(p.shop_name for p in products)) > len(products)//2 else 'moderat'}",
        ]
        for rec in recommendations:
            ws3.cell(row=row, column=1, value=f"• {rec}").font = INSIGHT_FONT
            ws3.merge_cells(f"A{row}:F{row}")
            row += 1

        for c in range(1, 7):
            ws3.column_dimensions[get_column_letter(c)].width = 25

    # Remove default "Sheet" if exists
    if "Sheet" in writer.book.sheetnames:
        del writer.book["Sheet"]

    buffer.seek(0)
    filename = f"MarketRadar_{search.keyword.replace(' ', '_')}.xlsx"

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
