from pathlib import Path
import sys
import os
import tempfile
import argparse

from PIL import Image, ImageFilter
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[1]
# Preserve the approved Windows fonts when available. On Linux, embed a
# Korean-face subset of Noto CJK (ReportLab cannot embed CFF TTC directly).
FONTS = Path(os.environ.get('HK3_WINDOWS_FONT_DIR', 'C:/Windows/Fonts'))
windows_faces = [('Body', 'malgun.ttf'), ('Strong', 'malgunbd.ttf'), ('Title', 'HANBatangB.ttf')]
fallback = not all((FONTS / filename).is_file() for _, filename in windows_faces)
font_temp = tempfile.TemporaryDirectory()
if not fallback:
    for name, filename in windows_faces:
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename)))
else:
    from fontTools import subset
    from fontTools.ttLib import TTFont as FTFont, newTable
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen

    font_dir = Path(os.environ.get('HK3_FONT_DIR', '/usr/share/fonts/opentype/noto'))
    # The poster is a source template: include all event text in this file
    # before running it. Missing glyphs still fail explicitly in write().
    characters = Path(__file__).read_text(encoding='utf-8')
    for name, family in [('Body', 'SansCJK-Regular'), ('Strong', 'SansCJK-Bold'),
                         ('Title', 'SerifCJK-Bold')]:
        path = font_dir / ('Noto' + family + '.ttc')
        if not path.is_file():
            raise FileNotFoundError(f'{path}: run bash scripts/setup-cloud.sh or set HK3_FONT_DIR')
        ft = FTFont(path, fontNumber=1)  # Korean face in official Noto CJK TTC
        ss = subset.Subsetter()
        ss.populate(text=characters)
        ss.subset(ft)
        gs = ft.getGlyphSet()
        glyphs = {}
        for glyph in ft.getGlyphOrder():
            pen = TTGlyphPen(None)
            gs[glyph].draw(Cu2QuPen(pen, 1, reverse_direction=True))
            glyphs[glyph] = pen.glyph()
        del ft['CFF ']
        ft.sfntVersion = '\x00\x01\x00\x00'
        ft['glyf'] = newTable('glyf')
        ft['glyf'].glyphs = glyphs
        ft['loca'] = newTable('loca')
        for attr in ('maxZones maxTwilightPoints maxStorage maxFunctionDefs '
                     'maxInstructionDefs maxStackElements maxSizeOfInstructions '
                     'maxComponentElements maxComponentDepth').split():
            setattr(ft['maxp'], attr, 0)
        ft['maxp'].tableVersion = 65536
        ft['maxp'].maxZones = 1
        # CFF-derived metrics must be recalculated for the new glyf outlines.
        font_path = Path(font_temp.name) / (name + '.ttf')
        ft.save(font_path)
        pdfmetrics.registerFont(TTFont(name, str(font_path)))
    print('Noto CJK fallback: check line widths and appearance against the approved template.')

WIDTH, HEIGHT = 540, 696
PAPER = '#FAF8F2'
INK = '#202A25'
SECONDARY = '#46544B'
ACCENT = '#293F69'
RULE = '#D3D8E1'
LEFT, RIGHT = 44, 496
DETAIL = 145

output = ROOT / 'outputs'
parser = argparse.ArgumentParser(description='Render the copied 35th-colloquium source template.')
parser.add_argument('--watermark', action='store_true')
parser.add_argument('--output-dir', type=Path, help='New destination separate from the logo assets')
parser.add_argument('--png', action='store_true', help='Also render a 1080 × 1392 preview')
args = parser.parse_args()
watermark = args.watermark
destination = args.output_dir or output
destination.mkdir(parents=True, exist_ok=True)
filename = 'colloquium-35-watermark.pdf' if watermark else 'colloquium-35-poster.pdf'
pdf_path = destination / filename
if args.output_dir and (pdf_path.exists() or (args.png and pdf_path.with_suffix('.png').exists())):
    raise FileExistsError(pdf_path)
canvas = Canvas(str(pdf_path), pagesize=(WIDTH, HEIGHT))
canvas.setTitle('제35회 콜로키움')
canvas.setFillColor(HexColor(PAPER))
canvas.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)

if watermark:
    canvas.setFillColor(HexColor('#E5E7E9'))
    canvas.setFont('Title', 145)
    canvas.drawString(267, HEIGHT - 177, '35')

with Image.open(ROOT / 'work' / 'template-preview.png') as reference:
    scale = reference.width / WIDTH
    for source_box, x, top, width, opacity, sharpen in [
        ((401, 35, 505, 153), 405, 61, 91, 0.79, False),
        ((304, 29, 396, 161), 328, 46, 96, 1.16, True),
    ]:
        box = tuple(round(position * scale) for position in source_box)
        source = reference.crop(box).convert('L')
        if sharpen:
            source = source.filter(ImageFilter.UnsharpMask(radius=1.1, percent=105, threshold=3))
        alpha = source.point(lambda shade: max(0, min(255, round((247 - shade) * opacity))))
        artwork = Image.new('RGBA', source.size)
        artwork.putalpha(alpha)
        height = width * source.height / source.width
        canvas.drawImage(ImageReader(artwork), x, HEIGHT - top - height, width, height, mask='auto')


def write(value, x, y, size, face='Body', color=INK):
    glyphs = pdfmetrics.getFont(face).face.charToGlyph
    assert all(glyphs.get(ord(character)) for character in value), (
        face, [character for character in value if not glyphs.get(ord(character))]
    )
    if fallback:
        width = pdfmetrics.stringWidth(value, face, size)
        if width and x + width > RIGHT + 0.5:
            reduced = size * (RIGHT - x) / width
            if reduced < size * 0.9:
                raise ValueError(f'Fallback font requires reflow: {value}')
            size = reduced
    end = x + pdfmetrics.stringWidth(value, face, size)
    assert end <= RIGHT + 0.5, (value, end)
    canvas.setFillColor(HexColor(color))
    canvas.setFont(face, size)
    canvas.drawString(x, HEIGHT - y, value)
    return end


def rule(y, color=RULE, thickness=0.55):
    canvas.setStrokeColor(HexColor(color))
    canvas.setLineWidth(thickness)
    canvas.line(LEFT, HEIGHT - y, RIGHT, HEIGHT - y)


rule(28, ACCENT, 0.8)
canvas.drawImage(str(output / 'anyang-hk3-logo-cobalt-hires.png'),
                 LEFT, HEIGHT - 38 - 26.33, 135, 26.33, mask='auto')
canvas.setStrokeColor(HexColor(RULE))
canvas.setLineWidth(0.65)
canvas.line(187, HEIGHT - 43, 187, HEIGHT - 60)
write('제35회 콜로키움', 197, 56, 13.8, 'Title', ACCENT)
write('레지스의 라틴어', LEFT, 118, 25, 'Title')
write('『역경』 연구', LEFT - 2, 154, 32, 'Title', ACCENT)

canvas.setFillColor(HexColor('#F0F1F4'))
canvas.rect(LEFT, HEIGHT - 252, RIGHT - LEFT, 64, fill=1, stroke=0)
write('2026년 12월 15일(화) 오후 2시~5시', LEFT + 13, 207, 15, 'Strong', ACCENT)
write('안양대학교 HK 사업단 대강의실', LEFT + 13, 225, 12, 'Strong')
write('경기도 안양시 만안구 안양로 311 Project 500 타워 14층', LEFT + 13, 241, 10.8, 'Body', SECONDARY)

write('발표 및 토론', LEFT, 276, 12, 'Strong', ACCENT)
moderator_start = RIGHT - pdfmetrics.stringWidth('김보름', 'Strong', 11.5)
write('사회', moderator_start - 25, 276, 10.3, 'Body', ACCENT)
write('김보름', moderator_start, 276, 11.5, 'Strong')
rule(286, ACCENT, 0.65)

talks = [
    (309, '14:00–14:30', '방인', '경북대 명예교수', [
        '레지스 『역경』 주석에 나타난',
        '고대 중국과 고대 그리스·로마의 비교',
    ]),
    (378, '14:30–15:00', '윤석찬', '그리스 국립아테네대학교 문헌학부 고전문헌학과', [
        '레지스 『역경』 연구: 건괘와 곤괘를 중심으로',
    ]),
    (435, '15:00–15:30', '신승연', '서울대학교 서양고전학', [
        '레지스의 라틴어 『역경』 주석에서',
        '프로클로스(Proclus) 인용의 출처',
    ]),
    (510, '15:30–16:00', '김태주', '서울대학교 인문학연구원', [
        '『周易』 「繫辭下傳」 第十一章 번역 양상 고찰',
        '― 『周易諺解』와 국내 출간 『周易』 번역서를 중심으로 ―',
    ]),
]

for (y, time, name, affiliation, lines), next_baseline in zip(talks, [378, 435, 510, 588]):
    write(time, LEFT, y, 11.7, 'Strong', ACCENT)
    for index, line in enumerate(lines):
        supplementary = name == '김태주' and index == 1
        write(line, DETAIL, y + index * 17, 11.6 if supplementary else 13.4,
              'Body' if supplementary else 'Strong')
    speaker_y = y + 19 + 17 * (len(lines) - 1)
    name_end = write(name, DETAIL, speaker_y, 11, 'Strong')
    write(affiliation, name_end + 8, speaker_y, 10.5, 'Body', SECONDARY)
    rule(next_baseline - 22, RULE, 0.45)

write('16:00–17:00', LEFT, 588, 11.7, 'Strong', ACCENT)
write('종합토론', DETAIL, 588, 13.4, 'Strong')

rule(612, ACCENT, 0.65)
host_color = '#394F9B'
write('주최', LEFT, 641, 10.8, 'Strong', host_color)
for filename, x, top, width, aspect in [
    ('anyang-hk3-logo-cobalt-hires.png', 89, 626, 117, 1600 / 312),
    ('snu-classical-studies-logo-light-background.png', 222, 631, 196.56, 2560 / 288),
]:
    height = width / aspect
    with Image.open(output / filename) as original:
        logo = Image.new('RGBA', original.size, host_color)
        logo.putalpha(original.getchannel('A'))
    canvas.drawImage(ImageReader(logo), x, HEIGHT - top - height, width, height, mask='auto')
write('시나브로공방', 432, 641, 10.2, 'Strong', host_color)
canvas.linkURL('https://ih.snu.ac.kr/clusters/', (222, HEIGHT - 654, 418.56, HEIGHT - 631), relative=0)

write('후원', LEFT, 672, 10.8, 'Strong', host_color)
for filename, x, center_y, height in [
    ('sponsor-moe-horizontal.png', 89, 668, 17.5),
    ('sponsor-nrf.png', 157, 668, 17.5),
]:
    with Image.open(ROOT / 'work' / filename) as source:
        sponsor = source.crop(source.getchannel('A').getbbox())
    width = height * sponsor.width / sponsor.height
    canvas.drawImage(ImageReader(sponsor), x, HEIGHT - center_y - height / 2, width, height, mask='auto')

canvas.showPage()
canvas.save()

if args.png:
    import pymupdf
    with pymupdf.open(pdf_path) as doc:
        doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False).save(pdf_path.with_suffix('.png'))
font_temp.cleanup()
