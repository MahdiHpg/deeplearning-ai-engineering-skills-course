# -*- coding: utf-8 -*-
import sys
from pathlib import Path
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parent.parent
active_marker = BASE_DIR / ".active_pdf.txt"
if active_marker.is_file():
    PDF_PATH = Path(active_marker.read_text(encoding="utf-8").strip())
else:
    PDF_PATH = BASE_DIR / "AI-Engineering-Skills-Map-FA.pdf"

CHAPTERS_META = [
    {"id": "chapter-00", "num": "۰۰", "title": "پیش‌گفتار، نقشه کلی و ساختار دوره", "match": "پیش‌گفتار، نقشه کلی"},
    {"id": "chapter-01", "num": "۰۱", "title": "ستون ۱: ساخت و استقرار برنامه‌های هوش مصنوعی", "match": "ساخت و استقرار برنامه‌های هوش مصنوعی"},
    {"id": "chapter-02", "num": "۰۲", "title": "ستون ۲: مبانی مهندسی نرم‌افزار", "match": "مبانی مهندسی نرم‌افزار"},
    {"id": "chapter-03", "num": "۰۳", "title": "ستون ۳: کار با ایجنت‌های کدنویسی", "match": "کار با ایجنت‌های کدنویسی"},
    {"id": "chapter-04", "num": "۰۴", "title": "ستون ۴: شکل‌دهی به محصول و ساخت", "match": "شکل‌دهی به محصول و ساخت"},
    {"id": "chapter-05", "num": "۰۵", "title": "نقشه راه شغلی، واژه‌نامه و چیت‌شیت مرجع", "match": "نقشه راه شغلی، واژه‌نامه"},
]

SKILLS_META = [
    ("1.1", "۱.۱", "۱.۱ مبانی مدل‌های زبان بزرگ (LLM foundations)"),
    ("1.2", "۱.۲", "۱.۲ زمینه‌سازی مدل‌ها با داده (Grounding models with data)"),
    ("1.3", "۱.۳", "۱.۳ ساخت سیستم‌های عامل‌محور (Building agentic systems)"),
    ("1.4", "۱.۴", "۱.۴ توسعه مبتنی بر ارزیابی (Evaluation-driven development)"),
    ("1.5", "۱.۵", "۱.۵ عملیات در پروداکشن (Operating in production)"),
    ("1.6", "۱.۶", "۱.۶ مبانی یادگیری ماشین (Machine learning foundations)"),
    ("2.1", "۲.۱", "۲.۱ ساخت برنامه‌های فول‌استک (Building full-stack applications)"),
    ("2.2", "۲.۲", "۲.۲ مدیریت داده (Managing data)"),
    ("2.3", "۲.۳", "۲.۳ طراحی معماری سیستم (Designing system architectures)"),
    ("2.4", "۲.۴", "۲.۴ امن‌سازی و پایداری سیستم‌ها (Making systems secure and reliable)"),
    ("2.5", "۲.۵", "۲.۵ مقیاس‌پذیری و عملیات پروداکشن (Scaling and operating in production)"),
    ("3.1", "۳.۱", "۳.۱ هدایت جریان کار (Directing the workflow)"),
    ("3.2", "۳.۲", "۳.۲ توانمندسازی استقلال ایجنت (Enabling agent autonomy)"),
    ("3.3", "۳.۳", "۳.۳ بازبینی و تایید کار (Reviewing the work)"),
    ("3.4", "۳.۴", "۳.۴ سفارشی‌سازی ایجنت و محیط آن (Customizing the agent)"),
    ("3.5", "۳.۵", "۳.۵ مبانی ایجنت‌های کدنویسی (Coding agent foundations)"),
    ("4.1", "۴.۱", "۴.۱ پیشبرد حلقه ساخت (Driving the build loop)"),
    ("4.2", "۴.۲", "۴.۲ تصمیم‌گیری محصولی (Making product decisions)"),
    ("4.3", "۴.۳", "۴.۳ ارتباط‌گیری و رهبری (Communicating and leading)"),
    ("4.4", "۴.۴", "۴.۴ مالکیت با عاملیت بالا (High agency ownership)"),
]


def inject_bookmarks():
    doc = pymupdf.open(str(PDF_PATH))
    print(f"PDF bar-gozari shod: {len(doc)} safe.")

    chapter_pages = {}
    skill_pages = {}

    # Read exact link destinations from TOC & Skills Tree pages (pages 2..4)
    for p_idx in range(1, min(5, len(doc))):
        page = doc[p_idx]
        for link in page.get_links():
            dest = link.get("page")
            rect = link.get("from")
            if dest is None or rect is None:
                continue
            dest_1based = dest + 1
            box_text = page.get_textbox(rect).strip()

            for ch in CHAPTERS_META:
                if ch["id"] not in chapter_pages and ch["match"] in box_text:
                    chapter_pages[ch["id"]] = dest_1based

            for code, fa_code, _ in SKILLS_META:
                if code not in skill_pages and (fa_code in box_text or code in box_text):
                    skill_pages[code] = dest_1based

    final_toc = [
        [1, "جلد و شناسنامه کتاب", 1],
        [1, "فهرست مطالب و نقشه کلان", 2],
    ]

    for ch in CHAPTERS_META:
        p = chapter_pages.get(ch["id"])
        if p:
            final_toc.append([1, f"فصل {ch['num']}: {ch['title']}", p])

        prefix = None
        if ch["id"] == "chapter-01":
            prefix = "1."
        elif ch["id"] == "chapter-02":
            prefix = "2."
        elif ch["id"] == "chapter-03":
            prefix = "3."
        elif ch["id"] == "chapter-04":
            prefix = "4."

        if prefix:
            for code, _, stitle in SKILLS_META:
                if code.startswith(prefix) and code in skill_pages:
                    final_toc.append([2, stitle, skill_pages[code]])

    doc.set_toc(final_toc)
    doc.set_metadata({
        "title": "نقشه جامع مهارت‌های مهندسی هوش مصنوعی — DeepLearning.AI (نسخه فارسی)",
        "author": "Andrew Ng & DeepLearning.AI — تنظیم و گردآوری فارسی: مهدی حیدرپور (mahdi-hp.ir)",
        "subject": "AI Engineering Skills Map — آموزش جامع ۴ ستون و ۲۰ مهارت مهندسی هوش مصنوعی",
        "keywords": "AI Engineering, DeepLearning.AI, LLM, Coding Agents, RAG, Evals, Software Architecture"
    })

    temp_out = BASE_DIR / "temp_bookmarked.pdf"
    doc.save(str(temp_out), garbage=3, deflate=True)
    doc.close()

    temp_out.replace(PDF_PATH)
    print(f"Tadvin {len(final_toc)} bookmark anjam shod dar {PDF_PATH.name}")


if __name__ == "__main__":
    inject_bookmarks()
