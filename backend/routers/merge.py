from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from database import get_db
from models import SearchHistory, Product, Review, User
from schemas import MergeRequest, MergeResponse, ProductResponse, MetricsResponse, ChartDataPoint
from routers.auth import require_auth
from services.mock_scraper import generate_chart_data

router = APIRouter(prefix="/api/merge", tags=["merge"])


@router.post("", response_model=MergeResponse)
def merge_searches(
    data: MergeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    unique_ids = list(dict.fromkeys(data.search_ids))
    if len(unique_ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimal 2 keyword berbeda harus dipilih untuk digabung"
        )

    searches = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.id.in_(unique_ids),
            SearchHistory.user_id == user.id,
        )
        .all()
    )

    if len(searches) != len(unique_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Beberapa riwayat pencarian tidak ditemukan"
        )

    keywords = [s.keyword for s in searches]
    all_search_ids = [s.id for s in searches]

    all_products = db.query(Product).filter(Product.search_id.in_(all_search_ids)).all()

    seen_urls = {}
    merged_products = []
    for p in all_products:
        url = p.shopee_url or f"no-url-{p.id}"
        if url in seen_urls:
            existing = seen_urls[url]
            if (p.sold_count or 0) > (existing.sold_count or 0):
                merged_products.remove(existing)
                merged_products.append(p)
                seen_urls[url] = p
        else:
            merged_products.append(p)
            seen_urls[url] = p

    if not merged_products:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tidak ada data produk dari keyword yang dipilih"
        )

    total_sold = sum(p.sold_count or 0 for p in merged_products)
    prices = [p.price for p in merged_products if p.price and p.price > 0]
    avg_price = sum(prices) // len(prices) if prices else 0
    ratings = [p.rating for p in merged_products if p.rating and p.rating > 0]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    total_reviews = sum(p.review_count or 0 for p in merged_products)
    velocities = [p.velocity for p in merged_products if p.velocity and p.velocity != "0%/jam"]
    top_velocity = velocities[0] if velocities else "0%/jam"

    merged_products.sort(key=lambda p: p.sold_count or 0, reverse=True)

    combined_keyword = " + ".join(keywords)

    topo_products = [p for p in merged_products if (getattr(p, "marketplace", "tokopedia") or "tokopedia") == "tokopedia"]
    tiktok_products = [p for p in merged_products if getattr(p, "marketplace", "tokopedia") == "tiktok"]
    shopee_products = [p for p in merged_products if getattr(p, "marketplace", "tokopedia") == "shopee"]

    chart_data_raw = []
    if topo_products:
        topo_dicts = [{"name": p.name, "price": p.price, "sold_count": p.sold_count, "rating": p.rating, "review_count": p.review_count or 0} for p in topo_products]
        chart_data_raw += generate_chart_data(combined_keyword, topo_dicts, marketplace="tokopedia")
    if tiktok_products:
        tiktok_dicts = [{"name": p.name, "price": p.price, "sold_count": p.sold_count, "rating": p.rating, "review_count": p.review_count or 0} for p in tiktok_products]
        chart_data_raw += generate_chart_data(combined_keyword, tiktok_dicts, marketplace="tiktok")
    if shopee_products:
        shopee_dicts = [{"name": p.name, "price": p.price, "sold_count": p.sold_count, "rating": p.rating, "review_count": p.review_count or 0} for p in shopee_products]
        chart_data_raw += generate_chart_data(combined_keyword, shopee_dicts, marketplace="shopee")
    chart_data = [ChartDataPoint(**d) for d in chart_data_raw]

    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    return MergeResponse(
        keywords=keywords,
        products=[ProductResponse.from_product(p) for p in merged_products],
        metrics=MetricsResponse(
            total_products=len(merged_products),
            avg_price=avg_price,
            market_volume=str(total_sold),
            top_velocity=top_velocity,
            total_tokopedia=len(topo_products),
            total_shopee=len(shopee_products),
            total_tiktok=len(tiktok_products),
        ),
        chart_data=chart_data,
        merged_at=synced_at,
    )


@router.post("/export")
def export_merged_excel(
    data: MergeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth),
):
    from fastapi.responses import StreamingResponse
    from io import BytesIO
    import pandas as pd
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.chart import BarChart, PieChart, Reference
    from openpyxl.chart.label import DataLabelList
    from openpyxl.chart.series import DataPoint

    if len(data.search_ids) < 2:
        raise HTTPException(status_code=400, detail="Minimal 2 keyword")

    searches = (
        db.query(SearchHistory)
        .filter(
            SearchHistory.id.in_(data.search_ids),
            SearchHistory.user_id == user.id,
        )
        .all()
    )
    if len(searches) != len(data.search_ids):
        raise HTTPException(status_code=404, detail="Riwayat tidak ditemukan")

    keywords = [s.keyword for s in searches]
    all_products = db.query(Product).filter(Product.search_id.in_([s.id for s in searches])).all()

    seen_urls = {}
    merged_products = []
    for p in all_products:
        url = p.shopee_url or f"no-url-{p.id}"
        if url in seen_urls:
            existing = seen_urls[url]
            if (p.sold_count or 0) > (existing.sold_count or 0):
                merged_products.remove(existing)
                merged_products.append(p)
                seen_urls[url] = p
        else:
            merged_products.append(p)
            seen_urls[url] = p

    merged_products.sort(key=lambda p: p.sold_count or 0, reverse=True)

    all_reviews = []
    for p in merged_products:
        reviews = db.query(Review).filter(Review.product_id == p.id).all()
        for r in reviews:
            all_reviews.append({
                "product_name": p.name,
                "username": r.username,
                "rating": r.rating,
                "comment": r.comment,
                "created_at": r.created_at,
            })

    total_sold = sum(p.sold_count or 0 for p in merged_products)
    total_reviews_count = sum(p.review_count or 0 for p in merged_products)
    prices = [p.price for p in merged_products if p.price and p.price > 0]
    avg_price = sum(prices) // len(prices) if prices else 0
    ratings = [p.rating for p in merged_products if p.rating and p.rating > 0]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    unique_shops = set(p.shop_name for p in merged_products if p.shop_name)
    velocities = [p.velocity for p in merged_products if p.velocity and p.velocity != "0%/jam"]
    top_velocity = velocities[0] if velocities else "0%/jam"

    budget = [p for p in merged_products if (p.price or 0) < 150000]
    mid = [p for p in merged_products if 150000 <= (p.price or 0) <= 500000]
    premium = [p for p in merged_products if (p.price or 0) > 500000]
    total = len(merged_products) or 1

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

    def _section_header(ws, row, title, col_end=6):
        ws.merge_cells(f"A{row}:{get_column_letter(col_end)}{row}")
        ws[f"A{row}"] = title
        ws[f"A{row}"].font = SUBTITLE_FONT
        ws[f"A{row}"].fill = SECTION_FILL
        for c in range(1, col_end + 1):
            ws.cell(row=row, column=c).fill = SECTION_FILL
            ws.cell(row=row, column=c).border = THIN_BORDER

    combined_keyword = " + ".join(keywords)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:

        ws1 = writer.book.create_sheet("Ringkasan Gabungan", 0)
        ws1.sheet_properties.tabColor = "0D9488"
        ws1.freeze_panes = "A5"

        ws1.merge_cells("A1:F1")
        ws1["A1"] = "LAPORAN GABUNGAN ANALISIS PASAR"
        ws1["A1"].font = TITLE_FONT
        ws1["A1"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A2:F2")
        ws1["A2"] = f'Keyword: "{combined_keyword}"'
        ws1["A2"].font = SUBTITLE_FONT
        ws1["A2"].alignment = Alignment(horizontal="center")

        ws1.merge_cells("A3:F3")
        ws1["A3"] = f"Digabung dari {len(keywords)} keyword - MarketRadar"
        ws1["A3"].font = Font(name="Calibri", size=10, color="94A3B8")
        ws1["A3"].alignment = Alignment(horizontal="center")

        row = 5
        _section_header(ws1, row, "SUMBER DATA")
        row += 1
        for kw in keywords:
            ws1.cell(row=row, column=1, value=f"  Keyword: {kw}").font = VALUE_FONT
            ws1.merge_cells(f"A{row}:F{row}")
            for c in range(1, 7):
                ws1.cell(row=row, column=c).border = THIN_BORDER
            row += 1

        row += 1
        _section_header(ws1, row, "RINGKASAN PASAR GABUNGAN")
        row += 1
        summary_items = [
            ("Total Produk (Unik)", f"{len(merged_products)} produk"),
            ("Rata-rata Harga", f"Rp {avg_price:,}"),
            ("Volume Pasar (Total Terjual)", f"{total_sold:,} unit"),
            ("Top Velocity", top_velocity),
            ("Rating Rata-rata", f"{avg_rating:.1f} / 5.0"),
            ("Total Ulasan", f"{total_reviews_count:,}"),
            ("Jumlah Toko", f"{len(unique_shops)} toko"),
        ]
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
        for c, h in enumerate(["Rank", "Nama Produk", "Terjual", "Harga", "Rating", "Toko"], 1):
            cell = ws1.cell(row=row, column=c, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1
        for i, p in enumerate(merged_products[:5], 1):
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

        chart_data_row = row + 1
        ws1.cell(row=chart_data_row, column=1, value="Produk")
        ws1.cell(row=chart_data_row, column=2, value="Terjual")
        for i, p in enumerate(merged_products[:5]):
            ws1.cell(row=chart_data_row + 1 + i, column=1, value=(p.name or "")[:30])
            ws1.cell(row=chart_data_row + 1 + i, column=2, value=p.sold_count or 0)
        chart1 = BarChart()
        chart1.type = "col"
        chart1.style = 10
        chart1.title = "Top 5 Produk Terlaris (Gabungan)"
        chart1.y_axis.title = "Jumlah Terjual"
        chart1.width = 22
        chart1.height = 13
        data_ref = Reference(ws1, min_col=2, min_row=chart_data_row, max_row=chart_data_row + min(5, len(merged_products)))
        cats_ref = Reference(ws1, min_col=1, min_row=chart_data_row + 1, max_row=chart_data_row + min(5, len(merged_products)))
        chart1.add_data(data_ref, titles_from_data=True)
        chart1.set_categories(cats_ref)
        chart1.series[0].graphicalProperties.solidFill = "0D9488"
        ws1.add_chart(chart1, f"A{chart_data_row + 7}")

        row = chart_data_row + 24
        _section_header(ws1, row, "DISTRIBUSI HARGA")
        row += 1
        for label, group in [("Budget (< Rp 150.000)", budget), ("Mid-Range (Rp 150rb - 500rb)", mid), ("Premium (> Rp 500.000)", premium)]:
            ws1.cell(row=row, column=1, value=label).font = LABEL_FONT
            ws1.cell(row=row, column=1).border = THIN_BORDER
            ws1.cell(row=row, column=2, value=f"{len(group)} produk").font = VALUE_FONT
            ws1.cell(row=row, column=2).border = THIN_BORDER
            ws1.cell(row=row, column=3, value=f"{len(group)/total*100:.0f}%").font = INSIGHT_FONT
            ws1.cell(row=row, column=3).border = THIN_BORDER
            avg_seg = sum(p.price or 0 for p in group) // len(group) if group else 0
            ws1.cell(row=row, column=4, value=f"Rp {avg_seg:,}").font = VALUE_FONT
            ws1.cell(row=row, column=4).border = THIN_BORDER
            row += 1

        pie_row = row + 1
        ws1.cell(row=pie_row, column=1, value="Segmen")
        ws1.cell(row=pie_row, column=2, value="Jumlah")
        ws1.cell(row=pie_row + 1, column=1, value="Budget")
        ws1.cell(row=pie_row + 1, column=2, value=len(budget))
        ws1.cell(row=pie_row + 2, column=1, value="Mid-Range")
        ws1.cell(row=pie_row + 2, column=2, value=len(mid))
        ws1.cell(row=pie_row + 3, column=1, value="Premium")
        ws1.cell(row=pie_row + 3, column=2, value=len(premium))
        chart2 = PieChart()
        chart2.title = "Distribusi Segmen Harga"
        chart2.width = 18
        chart2.height = 13
        pie_data = Reference(ws1, min_col=2, min_row=pie_row, max_row=pie_row + 3)
        pie_cats = Reference(ws1, min_col=1, min_row=pie_row + 1, max_row=pie_row + 3)
        chart2.add_data(pie_data, titles_from_data=True)
        chart2.set_categories(pie_cats)
        chart2.dataLabels = DataLabelList()
        chart2.dataLabels.showPercent = True
        chart2.dataLabels.showVal = True
        for i, color in enumerate(["22C55E", "F59E0B", "EF4444"]):
            pt = DataPoint(idx=i)
            pt.graphicalProperties.solidFill = color
            chart2.series[0].data_points.append(pt)
        ws1.add_chart(chart2, f"A{pie_row + 5}")

        ws1.column_dimensions["A"].width = 35
        ws1.column_dimensions["B"].width = 40
        ws1.column_dimensions["C"].width = 18
        ws1.column_dimensions["D"].width = 18
        ws1.column_dimensions["E"].width = 15
        ws1.column_dimensions["F"].width = 25

        ws2 = writer.book.create_sheet("Data Produk Gabungan", 1)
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

        for idx, p in enumerate(merged_products, 1):
            row = idx + 1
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
            if idx % 2 == 0:
                for c in range(1, len(headers) + 1):
                    if ws2.cell(row=row, column=c).fill == PatternFill():
                        ws2.cell(row=row, column=c).fill = ALT_ROW_FILL
            for c in range(1, len(headers) + 1):
                ws2.cell(row=row, column=c).border = THIN_BORDER

        col_widths = [5, 45, 15, 12, 10, 10, 25, 15, 15]
        for i, w in enumerate(col_widths, 1):
            ws2.column_dimensions[get_column_letter(i)].width = w

        if all_reviews:
            ws3 = writer.book.create_sheet("Ulasan Gabungan", 2)
            ws3.sheet_properties.tabColor = "D97706"
            ws3.freeze_panes = "A2"
            review_headers = ["No", "Produk", "Username", "Rating", "Komentar", "Tanggal"]
            for col_idx, header in enumerate(review_headers, 1):
                cell = ws3.cell(row=1, column=col_idx, value=header)
                cell.font = HEADER_FONT
                cell.fill = HEADER_FILL
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = THIN_BORDER
            ws3.row_dimensions[1].height = 30
            for idx, r in enumerate(all_reviews, 1):
                row = idx + 1
                ws3.cell(row=row, column=1, value=idx).font = VALUE_FONT
                ws3.cell(row=row, column=1).alignment = Alignment(horizontal="center")
                ws3.cell(row=row, column=2, value=(r["product_name"] or "")[:60]).font = VALUE_FONT
                ws3.cell(row=row, column=3, value=r["username"] or "Anonymous").font = VALUE_FONT
                rc = ws3.cell(row=row, column=4, value=r["rating"] or 0)
                rc.font = Font(name="Calibri", size=11, bold=True, color="D97706")
                rc.number_format = "0.0"
                if (r["rating"] or 0) >= 4.5:
                    rc.fill = GREEN_FILL
                elif (r["rating"] or 0) >= 4.0:
                    rc.fill = YELLOW_FILL
                elif (r["rating"] or 0) > 0:
                    rc.fill = RED_FILL
                ws3.cell(row=row, column=5, value=(r["comment"] or "")[:200]).font = Font(name="Calibri", size=10, color="475569")
                ws3.cell(row=row, column=5).alignment = Alignment(wrap_text=True)
                if r["created_at"]:
                    ws3.cell(row=row, column=6, value=r["created_at"].strftime("%d %b %Y %H:%M")).font = VALUE_FONT
                if idx % 2 == 0:
                    for c in range(1, len(review_headers) + 1):
                        ws3.cell(row=row, column=c).fill = ALT_ROW_FILL
                for c in range(1, len(review_headers) + 1):
                    ws3.cell(row=row, column=c).border = THIN_BORDER
            review_col_widths = [5, 45, 20, 10, 60, 18]
            for i, w in enumerate(review_col_widths, 1):
                ws3.column_dimensions[get_column_letter(i)].width = w

    if "Sheet" in writer.book.sheetnames:
        del writer.book["Sheet"]

    buffer.seek(0)
    filename = f"MarketRadar_Gabungan_{len(keywords)}_keyword.xlsx"

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
