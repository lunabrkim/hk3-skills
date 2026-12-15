"""Build and decode a QR PNG and a printable A4 notice without network access."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

import pymupdf as pdf
from PIL import Image
from reportlab.graphics.barcode.qr import qrencoder
import zxingcpp


def encode(link):
    parts = urlsplit(link)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or not link.isascii() or any(ord(c) <= 32 or ord(c) == 127 for c in link)):
        raise ValueError("공유 메뉴에서 복사한 HTTPS 주소를 사용한다. 한글 주소는 URL 인코딩이 필요하다.")
    qr = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    qr.addData(link)
    qr.make()
    if len(qr.modules) > 113:
        raise ValueError("인쇄용으로 너무 복잡하다. 원본 서비스의 짧은 공유 주소를 사용한다.")
    return qr.modules


def draw(page, rect, grid):
    page.draw_rect(rect, color=None, fill=(1, 1, 1))
    unit = rect.width / (len(grid) + 8)
    shape = page.new_shape()
    for i, row in enumerate(grid):
        start = None
        for j, black in enumerate(row + [False]):
            if black and start is None:
                start = j
            if not black and start is not None:
                y = rect.y0 + (i + 4) * unit
                shape.draw_rect(pdf.Rect(rect.x0 + (start + 4) * unit, y,
                                         rect.x0 + (j + 4) * unit, y + unit))
                start = None
    shape.finish(color=None, fill=(0, 0, 0))
    shape.commit()


def notice(cfg, grid, info):
    doc = pdf.open()
    page = doc.new_page(width=595.28, height=841.89)
    navy = (.16, .247, .412)
    ink = (.12, .17, .14)
    font = pdf.Font("korea")

    def center(y, msg, size, bold=False, color=navy):
        if not msg:
            return
        if any(not font.has_glyph(ord(c)) for c in msg):
            raise ValueError("글꼴에 없는 문자가 있다. 행사 문구를 확인한다.")
        size = min(size, 507 / font.text_length(msg, fontsize=1))
        if size < 11:
            raise ValueError("문구를 줄이거나 제목을 두 행으로 나눈다.")
        writer = pdf.TextWriter(page.rect)
        x = (page.rect.width - font.text_length(msg, fontsize=size)) / 2
        writer.append((x, y), msg, font=font, fontsize=size)
        writer.write_text(page, color=color, render_mode=2 if bold else 0)

    page.draw_rect(page.rect, fill=(.98, .973, .949), color=None)
    for y in (46, 766):
        page.draw_line((45, y), (550, y), color=navy)
    center(86, cfg["event"], 15, True)
    titles = cfg["title"].splitlines()
    if len(titles) not in (1, 2):
        raise ValueError("제목은 한두 행으로 작성한다.")
    for i, line in enumerate(titles):
        center(145 if len(titles) == 1 else 127 + 32*i, line, 28, True, ink)
    center(214, "자료집 다운로드", 37, True)
    rect = pdf.Rect(126.64, 248, 468.64, 590)
    draw(page, rect, grid)
    center(635, "휴대전화 카메라로 QR코드를 스캔해 주세요.", 17, True)
    center(669, cfg.get("instruction", "자료집이 열리면 다운로드 아이콘을 눌러 저장하세요."), 14, False, ink)
    center(715, info, 12, True)
    center(799, cfg.get("footer", ""), 12)
    page.insert_link({"kind": pdf.LINK_URI, "from": rect, "uri": cfg["url"]})
    doc.subset_fonts()
    return doc.tobytes(garbage=4, deflate=True)


def verify(pix, link):
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    code = zxingcpp.read_barcode(image)
    if code is None or code.text != link:
        raise ValueError("QR 판독 결과가 주소와 일치하지 않는다.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path, help="새 결과 폴더")
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8-sig"))
    link = cfg["url"]
    grid = encode(link)
    info = "PDF"
    if cfg.get("pdf"):
        path = args.config.parent / cfg["pdf"]
        with pdf.open(path) as source:
            if not source.is_pdf or source.needs_pass:
                raise ValueError("열람 가능한 PDF 파일이 필요하다.")
            info += f"    /    {len(source)}쪽    /    {path.stat().st_size/1000000:.1f} MB"
    side = (len(grid) + 8) * 24
    with pdf.open() as png_doc:
        page = png_doc.new_page(width=side, height=side)
        draw(page, page.rect, grid)
        png = page.get_pixmap().tobytes("png")
    verify(pdf.Pixmap(png), link)
    data = notice(cfg, grid, info)
    with pdf.open(stream=data, filetype="pdf") as result:
        verify(result[0].get_pixmap(dpi=150), link)
        if result[0].get_links()[0]["uri"] != link:
            raise ValueError("PDF 링크 확인 필요")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "QR.png").write_bytes(png)
    (args.output / "QR_A4.pdf").write_bytes(data)
    print("PNG와 A4의 QR 판독 및 PDF 링크 일치 확인. 실제 공유 권한은 별도 확인 필요.")


if __name__ == "__main__":
    main()
