"""Exercise all three skills with public template assets and fictional inputs."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf as pdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


def run(script, *args):
    subprocess.run([sys.executable, str(script), *map(str, args)], check=True, cwd=ROOT)


def sample_pdf(path, width, height, pages):
    with pdf.open() as doc:
        for i in range(pages):
            page = doc.new_page(width=width, height=height)
            page.insert_text((40, 50), f"Fictional test page {i+1}")
        doc.save(path)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory(prefix="hk3-test-") as directory:
        work = Path(directory)
        run(SKILLS / "artifact-template-colloquium/assets/layout/work/colloquium-poster.py",
            "--output-dir", work / "poster", "--png")
        poster = work / "poster/colloquium-35-poster.pdf"
        with pdf.open(poster) as doc:
            assert len(doc) == 1 and doc[0].rect == pdf.Rect(0, 0, 540, 696)
            assert "콜로키움" in doc[0].get_text()
        with Image.open(poster.with_suffix(".png")) as preview:
            assert preview.size == (1080, 1392)

        # Never use real manuscripts or share URLs in tests.
        sample_pdf(work / "poster.pdf", 540, 696, 1)
        sample_pdf(work / "paper.pdf", 595, 842, 2)
        sample_pdf(work / "slides.pdf", 960, 540, 3)
        cfg = {
            "event": "가상 콜로키움", "series": "시험 행사",
            "title": ["동서철학 연구", "가상 시험"], "date": "2027년 1월 1일",
            "place": "가상 장소", "address": "시험용 주소", "poster": "poster.pdf",
            "photos": [], "moderator": "가상 사회자", "discussion": "16:00–17:00",
            "talks": [
                {"time": "14:00–15:00", "title": ["한문과 라틴어", "― 理와 λογος ―"],
                 "name": "발표자 가", "affiliation": "시험 기관", "file": "paper.pdf"},
                {"time": "15:00–16:00", "title": ["슬라이드"],
                 "name": "발표자 나", "affiliation": "시험 기관", "file": "slides.pdf", "slides": True},
                {"time": "16:00", "title": ["미수령 원고"],
                 "name": "발표자 다", "affiliation": "시험 기관", "file": None}
            ]
        }
        write_json(work / "booklet.json", cfg)
        run(SKILLS / "colloquium-booklet/scripts/booklet.py", work / "booklet.json", work / "booklet.pdf")
        with pdf.open(work / "booklet.pdf") as doc:
            assert len(doc) == 14
            assert [link["page"] for link in doc[2].get_links()] == [4, 8, 12]
            assert len(doc.get_toc()) == 5
            assert "원고 수록 예정" in doc[12].get_text()
        link = "https://example.org/booklet.pdf"
        write_json(work / "qr.json", {"event": "가상 콜로키움", "title": "시험 자료집",
                                     "footer": "가상 행사", "url": link, "pdf": "booklet.pdf"})
        run(SKILLS / "colloquium-qr/scripts/make_qr.py", work / "qr.json", work / "qr")
        assert (work / "qr/QR.png").is_file()
        with pdf.open(work / "qr/QR_A4.pdf") as doc:
            assert len(doc) == 1 and doc[0].get_links()[0]["uri"] == link
    print("PASS: poster PDF/PNG, booklet pagination and links, QR PNG/A4 decode and link")


if __name__ == "__main__":
    main()
