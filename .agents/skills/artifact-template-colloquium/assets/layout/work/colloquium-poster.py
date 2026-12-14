from pathlib import Path
import sys

from PIL import Image, ImageFilter
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[1]
FONTS = Path('C:/Windows/Fonts')
for name, filename in [
    ('Body', 'malgun.ttf'), ('Strong', 'malgunbd.ttf'), ('Title', 'HANBatangB.ttf')
]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / filename)))

WIDTH, HEIGHT = 540, 696
PAPER = '#FAF8F2'
INK = '#202A25'
SECONDARY = '#46544B'
ACCENT = '#293F69'
RULE = '#D3D8E1'
LEFT, RIGHT = 44, 496
DETAIL = 145

output = ROOT / 'outputs'
watermark = '--watermark' in sys.argv[1:]
filename = 'colloquium-35-watermark.pdf' if watermark else 'colloquium-35-poster.pdf'
canvas = Canvas(str(output / filename), pagesize=(WIDTH, HEIGHT))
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
