# -*- coding: utf-8 -*-
"""
DeepLearning.AI - AI Engineering Skills Map (Complete Persian Educational Edition)
Builds a self-contained, responsive RTL HTML5 book and prepares it for Brave CDP PDF rendering.
"""

import os
import re
import sys
import io
import base64
import datetime
import mimetypes
from pathlib import Path
import qrcode
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.formatters import HtmlFormatter

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = BASE_DIR / "chapters"
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"

SOURCE_URL = "https://www.deeplearning.ai/resources/ai-engineering-skills"

CHAPTERS_META = [
    {
        "id": "chapter-00",
        "file": "00-overview.md",
        "num": "۰۰",
        "title": "پیش‌گفتار، نقشه کلی و ساختار دوره",
        "en_title": "Overview & Research Context",
        "category": "نمای کلان",
        "summary": "تحلیل بیش از ۱۰٬۰۰۰ آگهی شغلی، ده‌ها مصاحبه تخصصی و معماری ۴ ستون و ۲۰ مهارت مهندسی هوش مصنوعی"
    },
    {
        "id": "chapter-01",
        "file": "01-pillar-building-ai-apps.md",
        "num": "۰۱",
        "title": "ستون ۱: ساخت و استقرار برنامه‌های هوش مصنوعی",
        "en_title": "Building and deploying AI applications",
        "category": "ستون اول (۶ مهارت)",
        "summary": "از مبانی LLM، زمینه‌سازی داده و سیستم‌های عامل‌محور تا توسعه مبتنی بر ارزیابی (Evals)، عملیات پروداکشن و مبانی ML"
    },
    {
        "id": "chapter-02",
        "file": "02-pillar-software-fundamentals.md",
        "num": "۰۲",
        "title": "ستون ۲: مبانی مهندسی نرم‌افزار",
        "en_title": "Software engineering fundamentals",
        "category": "ستون دوم (۵ مهارت)",
        "summary": "مبانی فول‌استک، مدیریت و معماری داده، طراحی معماری سیستم، امنیت Shift Left و مقیاس‌پذیری پروداکشن برای هدایت درست ایجنت‌ها"
    },
    {
        "id": "chapter-03",
        "file": "03-pillar-coding-agents.md",
        "num": "۰۳",
        "title": "ستون ۳: کار با ایجنت‌های کدنویسی",
        "en_title": "Using coding agents",
        "category": "ستون سوم (۵ مهارت)",
        "summary": "جریان کار ۳ مرحله‌ای برنامه‌ریزی، اجرا و پایش؛ تنظیم سطح استقلال ایجنت، بازبینی کار، شخصی‌سازی محیط (AGENTS.md/MCP) و شناخت حالت‌های شکست"
    },
    {
        "id": "chapter-04",
        "file": "04-pillar-shaping-the-build.md",
        "num": "۰۴",
        "title": "ستون ۴: شکل‌دهی به محصول و ساخت",
        "en_title": "Shaping the build",
        "category": "ستون چهارم (۴ مهارت)",
        "summary": "پیشبرد حلقه سریع ساخت، تصمیم‌گیری محصولی و کسب‌وکاری، هم‌افزایی و رهبری میان‌بخشی و مالکیت با عاملیت بالا"
    },
    {
        "id": "chapter-05",
        "file": "05-roadmap-and-cheatsheet.md",
        "num": "۰۵",
        "title": "نقشه راه شغلی، واژه‌نامه و چیت‌شیت مرجع",
        "en_title": "Career Roadmap, Glossary & Cheat-Sheet",
        "category": "جمع‌بندی و مرجع",
        "summary": "ماتریس اولویت مهارت‌ها بر اساس نقش شغلی، نقشه راه عملی ۹۰ روزه، خلاصه ۲۰ مهارت و واژه‌نامه دوزبانه"
    }
]

IMAGE_TRANSLATIONS = {
    "skills-map-overview": {
        "title": "📝 راهنما و ترجمه فارسی نقشه درختی مهارت‌های سایت DeepLearning.AI:",
        "items": [
            ("گره ریشه (جعبه مشکی بالا):", "AI ENGINEERING SKILLS — مهارت‌های مهندسی هوش مصنوعی."),
            ("ستون ۱ (Building & deploying AI applications):", "ساخت و استقرار برنامه‌های هوش مصنوعی (۶ مهارت: مبانی LLM، زمینه‌سازی با داده، سیستم‌های عامل‌محور، توسعه مبتنی بر ارزیابی، عملیات در پروداکشن، مبانی یادگیری ماشین)."),
            ("ستون ۲ (Software engineering fundamentals):", "مبانی مهندسی نرم‌افزار (۵ مهارت: ساخت فول‌استک، مدیریت داده، طراحی معماری سیستم، امن‌سازی و پایداری، مقیاس‌پذیری و عملیات پروداکشن)."),
            ("ستون ۳ (Using coding agents):", "کار با ایجنت‌های کدنویسی (۵ مهارت: هدایت جریان کار، توانمندسازی استقلال ایجنت، بازبینی کار، سفارشی‌سازی ایجنت و محیط آن، مبانی ایجنت‌های کدنویسی)."),
            ("ستون ۴ (Shaping the build):", "شکل‌دهی به محصول و ساخت (۴ مهارت: پیشبرد حلقه ساخت، تصمیم‌گیری محصولی، ارتباط‌گیری و رهبری، مالکیت با عاملیت بالا).")
        ]
    },
    "skills-map-pillar1-active": {
        "title": "📝 راهنمای نمای تعاملی نقشه سایت (حالت انتخاب یک ستون):",
        "items": [
            ("مسیر قرمز فعال:", "با کلیک روی هر گره در سایت، خط ارتباطی آن از ریشه تا مهارت مربوطه به رنگ قرمز درمی‌آید و سایر شاخه‌ها کمرنگ می‌شوند."),
            ("پنجره پیش‌نمایش (Popover):", "پس از کلیک، یک کارت خلاصه شامل شماره ستون/مهارت، توضیح کوتاه، کلیدواژه‌ها و دکمه «More ↓» برای پرش به بخش جزئیات باز می‌شود.")
        ]
    },
    "pillar1-skill-card": {
        "title": "📝 ترجمه و راهنمای ساختار کارت مهارتی ۱.۱ در سایت DeepLearning.AI:",
        "items": [
            ("نوار چسبان سمت چپ (On this page):", "فهرست هوشمند که با اسکرول کاربر، زیرمهارت‌های ستون فعال را باز می‌کند."),
            ("بخش HIGHLIGHTS (نکات کلیدی):", "«آشنایی با توکنایزیشن، پنجره زمینه، نمونه‌برداری، استدلال و فراخوانی ابزار. انتخاب مدل یا ترکیب مدل‌های مناسب و به‌کارگیری Fine-Tuning یا میزبانی شخصی (Self-Hosting) در زمان نیاز.»"),
            ("ستون توضیحات اصلی (سمت راست):", "تشریح چگونگی توکن‌بندی و تولید خروجی توسط LLM، زمان اعتماد یا شکست مدل‌ها، استفاده از مدل‌های چندوجهی، مصالحه پنجره زمینه، Cache Hits، مرز دانش، سطح تلاش استدلال، پارامترهای نمونه‌برداری و ابزارخوانی.")
        ]
    },
    "pillar3-workflow": {
        "title": "📝 ترجمه جریان کار ۳ مرحله‌ای کار با ایجنت‌های کدنویسی در سایت:",
        "items": [
            ("۰۱ — Planning (برنامه‌ریزی):", "شامل (۱) ایده‌پردازی، تحقیق، آزمایش و درک کدبیس موجود و (۲) نوشتن Spec شامل نیازمندی‌ها، طراحی فنی و معماری، سپس تولید پلن اجرا و بازبینی فرضیات، امنیت و پرهیز از پیچیدگی اضافه (Overengineering)."),
            ("۰۲ — Execution (اجرا):", "ساخت، تست و تایید با تعادل درست میان استقلال ایجنت و نظارت انسان: (۱) ساخت نرم‌افزار توسط ایجنت با سطح استقلال تنظیم‌شده و (۲) تایید خروجی با بررسی‌های خودکار یا انسانی."),
            ("۰۳ — Deployment and monitoring (استقرار و پایش):", "شامل (۱) استقرار از طریق پایپ‌لاین CI/CD یا دروازه‌های تایید انسانی و (۲) استفاده از ایجنت‌ها برای رصد لاگ‌ها، کشف خطاها و پیشنهاد یا اجرای بهبودها.")
        ]
    }
}


def to_fa_digits(text):
    fa_digits = {'0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴', '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'}
    for en, fa in fa_digits.items():
        text = text.replace(en, fa)
    return text


def get_accurate_dates():
    now = datetime.datetime.now()
    gy, gm, gd = now.year, now.month, now.day
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621
    gy2 = gy if gm > 2 else gy - 1
    days = 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 - 80 + gd + g_d_m[gm - 1]
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30

    shamsi_months = ['', 'فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
    weekdays_fa = ['دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنج‌شنبه', 'جمعه', 'شنبه', 'یک‌شنبه']
    greg_months_en = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    greg_months_fa = ['', 'ژانویه', 'فوریه', 'مارس', 'آوریل', 'مه', 'ژوئن', 'ژوئیه', 'اوت', 'سپتامبر', 'اکتبر', 'نوامبر', 'دسامبر']

    weekday_name = weekdays_fa[now.weekday()]
    raw_shamsi = f"{weekday_name} {jd} {shamsi_months[jm]} {jy}"
    shamsi_str = to_fa_digits(raw_shamsi)
    greg_str = f"{now.day} {greg_months_fa[now.month]} {now.year} ({now.day} {greg_months_en[now.month]} {now.year})"
    return shamsi_str, greg_str


def load_font_base64(font_path):
    with open(font_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def image_to_base64(img_path):
    mime_type, _ = mimetypes.guess_type(str(img_path))
    if not mime_type:
        mime_type = "image/png"
    with open(img_path, "rb") as f:
        return f"data:{mime_type};base64,{base64.b64encode(f.read()).decode('utf-8')}"


def generate_qr_base64(url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=4,
        border=1
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")


def build_persian_skills_tree_html():
    """Native RTL visual skills map matching DeepLearning.AI's 4-pillar tree structure"""
    pillars = [
        ("ستون ۱: ساخت و استقرار برنامه‌های AI", "#chapter-01", [
            ("۱.۱ مبانی مدل‌های زبان بزرگ", "#skill-1-1"),
            ("۱.۲ زمینه‌سازی مدل‌ها با داده", "#skill-1-2"),
            ("۱.۳ ساخت سیستم‌های عامل‌محور", "#skill-1-3"),
            ("۱.۴ توسعه مبتنی بر ارزیابی", "#skill-1-4"),
            ("۱.۵ عملیات در پروداکشن", "#skill-1-5"),
            ("۱.۶ مبانی یادگیری ماشین", "#skill-1-6"),
        ]),
        ("ستون ۲: مبانی مهندسی نرم‌افزار", "#chapter-02", [
            ("۲.۱ ساخت برنامه‌های فول‌استک", "#skill-2-1"),
            ("۲.۲ مدیریت داده", "#skill-2-2"),
            ("۲.۳ طراحی معماری سیستم", "#skill-2-3"),
            ("۲.۴ امن‌سازی و پایداری سیستم‌ها", "#skill-2-4"),
            ("۲.۵ مقیاس‌پذیری و عملیات پروداکشن", "#skill-2-5"),
        ]),
        ("ستون ۳: کار با ایجنت‌های کدنویسی", "#chapter-03", [
            ("۳.۱ هدایت جریان کار", "#skill-3-1"),
            ("۳.۲ توانمندسازی استقلال ایجنت", "#skill-3-2"),
            ("۳.۳ بازبینی و تایید کار", "#skill-3-3"),
            ("۳.۴ سفارشی‌سازی ایجنت و محیط آن", "#skill-3-4"),
            ("۳.۵ مبانی ایجنت‌های کدنویسی", "#skill-3-5"),
        ]),
        ("ستون ۴: شکل‌دهی به محصول و ساخت", "#chapter-04", [
            ("۴.۱ پیشبرد حلقه ساخت", "#skill-4-1"),
            ("۴.۲ تصمیم‌گیری محصولی", "#skill-4-2"),
            ("۴.۳ ارتباط‌گیری و رهبری", "#skill-4-3"),
            ("۴.۴ مالکیت با عاملیت بالا", "#skill-4-4"),
        ]),
    ]

    cols_html = ""
    for p_title, p_href, skills in pillars:
        skills_html = "".join(
            f'<a href="{href}" class="tree-skill-node">{label}</a>'
            for label, href in skills
        )
        cols_html += f"""
        <div class="tree-col">
          <a href="{p_href}" class="tree-pillar-node">{p_title}</a>
          <div class="tree-connector-v"></div>
          <div class="tree-skills-stack">
            {skills_html}
          </div>
        </div>
        """

    return f"""
<div class="skills-tree-board" aria-label="نقشه فارسی مهارت‌های مهندسی هوش مصنوعی">
  <div class="tree-board-topbar">
    <span class="tree-board-tag">// نقشه تعاملی مهارت‌های مهندسی هوش مصنوعی (نسخه فارسی)</span>
    <span class="tree-board-hint">روی هر ستون یا مهارت کلیک کنید تا مستقیم به آموزش آن بروید</span>
  </div>
  <div class="tree-root-wrap">
    <div class="tree-root-node">مهارت‌های مهندسی هوش مصنوعی (AI ENGINEERING SKILLS)</div>
  </div>
  <div class="tree-cols-grid">
    {cols_html}
  </div>
</div>
"""


def build_pillar_diagram_html(chapter_id):
    """Compact RTL visual diagrams reinforcing each pillar's core mental model"""
    if chapter_id == "chapter-01":
        return """
<div class="visual-diagram-card">
  <div class="visual-diagram-title">🔄 حلقه تکرارشونده مهندسی هوش مصنوعی و طیف سیستم‌های عامل‌محور</div>
  <div class="diagram-flow-row">
    <div class="diag-step diag-accent">۱. ساخت نمونه اولیه<br><small>Prompt + Grounding + Tools</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step">۲. بررسی Trace و خروجی<br><small>Error Analysis &amp; EDA</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step">۳. سنجش با Evals<br><small>Code + LLM-Judge + Human</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step diag-dark">۴. استقرار و پایش<br><small>Observability + Cost/Latency</small></div>
  </div>
</div>
"""
    if chapter_id == "chapter-02":
        return """
<div class="visual-diagram-card">
  <div class="visual-diagram-title">🏛️ تکامل معماری نرم‌افزار در طول چرخه حیات محصول</div>
  <div class="diagram-flow-row">
    <div class="diag-step">مرحله ۱: Prototype سریع<br><small>سادگی، سرعت آزمایش، Monolith</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step">مرحله ۲: اولین Production<br><small>تست، امنیت Shift Left، CI/CD</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step diag-accent">مرحله ۳: مقیاس‌پذیری (Scale)<br><small>Load Balancing، Sharding، Observability</small></div>
  </div>
</div>
"""
    if chapter_id == "chapter-03":
        return """
<div class="visual-diagram-card">
  <div class="visual-diagram-title">🤖 جریان کار ۳ مرحله‌ای کار با ایجنت‌های کدنویسی (DeepLearning.AI Workflow)</div>
  <div class="diagram-flow-row">
    <div class="diag-step diag-accent">۰۱. برنامه‌ریزی (Planning)<br><small>تحقیق و کدبیس + نوشتن Spec + بازبینی فرضیات</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step">۰۲. اجرا (Execution)<br><small>ساخت با استقلال کنترل‌شده + تست خودکار و انسانی</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step diag-dark">۰۳. استقرار و پایش<br><small>CI/CD + رصد لاگ و رفع خطا با ایجنت</small></div>
  </div>
</div>
"""
    if chapter_id == "chapter-04":
        return """
<div class="visual-diagram-card">
  <div class="visual-diagram-title">🚀 حلقه پرسرعت ساخت و شکل‌دهی محصول (High-Velocity Build Loop)</div>
  <div class="diagram-flow-row">
    <div class="diag-step diag-accent">ساخت و انتشار کوچک<br><small>Prototype / MVP / Feature</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step">دریافت بازخورد و آزمایش<br><small>User Empathy + A/B + Metrics</small></div>
    <span class="diag-arrow">←</span>
    <div class="diag-step diag-dark">تصمیم و مالکیت سرتاسری<br><small>Product/Business Sense + High Agency</small></div>
  </div>
</div>
"""
    return ""


def preprocess_markdown(md_text):
    # Strip raw [!NOTE] / [!TIP] tags if any slipped in
    md_text = re.sub(r'\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*', '', md_text)

    # Replace images with Base64 figures + Persian translation cards
    def img_replacer(match):
        alt = match.group(1).strip()
        src = match.group(2).strip()
        basename = os.path.basename(src)
        img_path = IMAGES_DIR / basename
        if not img_path.is_file():
            return match.group(0)
        data_uri = image_to_base64(img_path)
        stem = img_path.stem.lower()
        translation_html = ""
        if stem in IMAGE_TRANSLATIONS:
            info = IMAGE_TRANSLATIONS[stem]
            items_html = "".join(
                f'<div class="img-translation-item"><strong>{k}</strong> {v}</div>'
                for k, v in info["items"]
            )
            translation_html = (
                f'<div class="img-translation-card">'
                f'<div class="img-translation-header">{info["title"]}</div>'
                f'<div class="img-translation-body">{items_html}</div>'
                f'</div>'
            )
        caption = f'<figcaption class="img-caption">{alt}</figcaption>' if alt else ""
        return f'<figure class="img-figure"><img src="{data_uri}" alt="{alt}" loading="lazy" />{caption}{translation_html}</figure>'

    md_text = re.sub(r'!\[(.*?)\]\((.*?)\)', img_replacer, md_text)
    return md_text


def enhance_html(soup):
    # 1. Style skill headings (`## [1.1] ...`) with anchors and badges
    for h2 in soup.find_all('h2'):
        txt = h2.get_text().strip()
        m = re.match(r'^\[(\d+\.\d+)\]\s*(.+)$', txt)
        if m:
            code = m.group(1)
            rest = m.group(2)
            slug = f"skill-{code.replace('.', '-')}"
            h2['id'] = slug
            h2['class'] = h2.get('class', []) + ['skill-heading']
            h2.clear()
            pill = soup.new_tag('span', attrs={'class': 'skill-code-pill'})
            pill.string = f"[{code}]"
            title_span = soup.new_tag('span', attrs={'class': 'skill-heading-text'})
            title_span.string = rest
            h2.append(pill)
            h2.append(title_span)

    # 2. Style blockquotes as semantic callout boxes
    for bq in soup.find_all('blockquote'):
        txt = bq.get_text().strip()
        c_type = "callout-info"
        c_icon = "💡"
        c_title = "نکته کاربردی"
        if "⚠️" in txt or "هشدار" in txt:
            c_type = "callout-warning"
            c_icon = "⚠️"
            c_title = "هشدار و توجه مهم"
        elif "🛠️" in txt or "محلی" in txt or "Ollama" in txt:
            c_type = "callout-local"
            c_icon = "🛠️"
            c_title = "راهکار محلی و رایگان (بدون تحریم)"
        elif "🔑" in txt or "مهم" in txt:
            c_type = "callout-important"
            c_icon = "🔑"
            c_title = "نکته کلیدی"

        bq['class'] = bq.get('class', []) + ['callout', c_type]
        if not bq.find(class_='callout-header'):
            header_tag = soup.new_tag('div', attrs={'class': 'callout-header'})
            header_tag.string = f"{c_icon} {c_title}"
            # Strip redundant leading emoji+label from first paragraph if present
            first_p = bq.find('p')
            if first_p:
                first_html = first_p.decode_contents().strip()
                cleaned_html = re.sub(
                    r'^(?:[💡⚠️🛠️🔑]\s*)?<strong>\s*(?:نکته|هشدار|مهم|راهکار[^<]*?):?\s*</strong>\s*:?\s*',
                    '',
                    first_html
                )
                if cleaned_html != first_html:
                    first_p.clear()
                    first_p.append(BeautifulSoup(cleaned_html, 'html.parser'))
            bq.insert(0, header_tag)

    # 3. Wrap tables in responsive container
    for tbl in soup.find_all('table'):
        if not tbl.find_parent(class_='table-container'):
            container = soup.new_tag('div', attrs={'class': 'table-container'})
            tbl.wrap(container)

    # 4. Wrap code blocks in macOS developer frames
    lang_labels = {
        "PYTHON": "Python 🐍",
        "TYPESCRIPT": "TypeScript 🔷",
        "TS": "TypeScript 🔷",
        "JAVASCRIPT": "JavaScript 🟨",
        "BASH": "Terminal / Bash ⚡",
        "SH": "Shell 💻",
        "JSON": "JSON ⚙️",
        "YAML": "YAML ⚙️",
        "SQL": "SQL 🗄️",
        "MARKDOWN": "Markdown 📄",
        "MD": "Markdown 📄",
        "TEXT": "Text 📝",
    }

    for pre in soup.find_all('pre'):
        if pre.parent and 'code-block-wrapper' in pre.parent.get('class', []):
            continue
        code = pre.find('code')
        lang = "CODE"
        if code and code.get('class'):
            for cls in code['class']:
                if cls.startswith('language-'):
                    lang = cls.replace('language-', '').upper()
        badge_text = lang_labels.get(lang, f"{lang} 💻")

        wrapper = soup.new_tag('div', attrs={'class': 'code-block-wrapper'})
        header = soup.new_tag('div', attrs={'class': 'code-block-header'})
        dots = soup.new_tag('div', attrs={'class': 'code-dots'})
        for d in ['dot-red', 'dot-yellow', 'dot-green']:
            dots.append(soup.new_tag('span', attrs={'class': f'dot {d}'}))
        badge = soup.new_tag('span', attrs={'class': 'code-lang-badge'})
        badge.string = badge_text
        header.append(dots)
        header.append(badge)
        pre['class'] = pre.get('class', []) + ['codehilite']
        pre.wrap(wrapper)
        wrapper.insert(0, header)

    # 5. Force <details open> so answers are visible in PDF and print
    for det in soup.find_all('details'):
        det['open'] = ''

    return soup


def build_book():
    print("Bar-gozari font-haye Vazirmatn...")
    font_reg = load_font_base64(FONTS_DIR / "Vazirmatn-Regular.ttf")
    font_med = load_font_base64(FONTS_DIR / "Vazirmatn-Medium.ttf")
    font_bold = load_font_base64(FONTS_DIR / "Vazirmatn-Bold.ttf")

    pyg_css = HtmlFormatter(style='monokai').get_style_defs('.codehilite')
    qr_main = generate_qr_base64(SOURCE_URL)
    shamsi_date, greg_date = get_accurate_dates()

    css_styles = f"""
@font-face {{
  font-family: 'Vazirmatn';
  src: url(data:font/truetype;charset=utf-8;base64,{font_reg}) format('truetype');
  font-weight: 400;
  font-style: normal;
}}
@font-face {{
  font-family: 'Vazirmatn';
  src: url(data:font/truetype;charset=utf-8;base64,{font_med}) format('truetype');
  font-weight: 500;
  font-style: normal;
}}
@font-face {{
  font-family: 'Vazirmatn';
  src: url(data:font/truetype;charset=utf-8;base64,{font_bold}) format('truetype');
  font-weight: 700;
  font-style: normal;
}}

:root {{
  --brand: #e11d48;
  --brand-dark: #be123c;
  --brand-soft: #fff1f2;
  --brand-border: #fecdd3;
  --ink: #0f172a;
  --text: #334155;
  --muted: #64748b;
  --surface: #ffffff;
  --surface-alt: #f8fafc;
  --border: #e2e8f0;
}}

*, *::before, *::after {{
  box-sizing: border-box !important;
  margin: 0;
  padding: 0;
}}

html {{
  scroll-behavior: smooth;
  width: 100%;
  max-width: 100%;
  overflow-x: hidden;
}}

body {{
  font-family: 'Vazirmatn', 'Segoe UI Emoji', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 14.5px;
  line-height: 1.95;
  color: var(--text);
  background: #f1f5f9;
  direction: rtl;
  text-align: right;
  width: 100%;
  max-width: 100%;
  overflow-x: hidden;
}}

/* Responsive Screen Navigation Bar */
.screen-navbar {{
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(15, 23, 42, 0.94);
  backdrop-filter: blur(10px);
  color: #f8fafc;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 10px 18px;
}}

.screen-navbar-inner {{
  max-width: 1060px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}}

.nav-brand {{
  font-weight: 700;
  font-size: 13.5px;
  color: #fda4af;
  white-space: nowrap;
}}

.nav-links {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}}

.nav-pill {{
  color: #e2e8f0;
  text-decoration: none;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  white-space: nowrap;
  transition: background 0.2s ease;
}}

.nav-pill:hover {{
  background: var(--brand);
  color: #ffffff;
}}

/* Main Book Shell */
.book-shell {{
  max-width: 1040px;
  margin: 22px auto 40px auto;
  background: var(--surface);
  border-radius: 16px;
  box-shadow: 0 12px 36px -8px rgba(15, 23, 42, 0.12);
  padding: 28px 34px;
}}

/* Typography */
h1, h2, h3, h4 {{
  font-family: 'Vazirmatn', sans-serif;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.5;
  page-break-after: avoid;
  break-after: avoid;
}}

h1 {{
  font-size: 24px;
  margin: 26px 0 14px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--brand-border);
  color: var(--brand-dark);
}}

h2 {{
  font-size: 18.5px;
  margin: 26px 0 12px 0;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border);
}}

h2.skill-heading {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  background: linear-gradient(90deg, #ffffff 0%, #fff1f2 100%);
  border: 1px solid var(--brand-border);
  border-right: 5px solid var(--brand);
  border-radius: 10px;
  padding: 10px 14px;
  margin-top: 30px;
}}

.skill-code-pill {{
  font-family: 'Cascadia Code', Consolas, monospace;
  direction: ltr;
  background: var(--ink);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 6px;
  white-space: nowrap;
  overflow-wrap: normal !important;
}}

.skill-heading-text {{
  color: var(--ink);
  font-size: 17.5px;
}}

h3 {{
  font-size: 15.5px;
  color: #0f766e;
  margin: 18px 0 8px 0;
}}

p {{
  margin-bottom: 13px;
  color: var(--text);
  text-align: justify;
  text-justify: inter-word;
}}

ul, ol {{
  margin: 8px 0 16px 0;
  padding-right: 22px;
}}

li {{
  margin-bottom: 6px;
}}

a {{
  color: var(--brand-dark);
  text-decoration: none;
  font-weight: 500;
}}

a:hover {{
  text-decoration: underline;
}}

/* Cover Page */
.cover-page {{
  page-break-after: always;
  break-after: page;
  min-height: 248mm;
  padding: 26mm 20mm 20mm 20mm;
  background:
    radial-gradient(circle at 15% 15%, rgba(225, 29, 72, 0.25), transparent 45%),
    radial-gradient(circle at 85% 85%, rgba(56, 189, 248, 0.16), transparent 45%),
    linear-gradient(145deg, #090d16 0%, #0f172a 55%, #1e1b4b 100%);
  color: #ffffff;
  border-radius: 14px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 28px;
}}

.cover-badge {{
  display: inline-block;
  background: rgba(244, 63, 94, 0.2);
  color: #fda4af;
  border: 1px solid rgba(253, 164, 175, 0.4);
  padding: 6px 16px;
  border-radius: 999px;
  font-size: 12.5px;
  font-weight: 700;
  margin-bottom: 18px;
  white-space: nowrap;
}}

.cover-title {{
  font-size: 34px;
  font-weight: 700;
  line-height: 1.4;
  color: #ffffff;
  border: none;
  margin: 0 0 14px 0;
  padding: 0;
}}

.cover-subtitle {{
  font-size: 16px;
  line-height: 1.85;
  color: #e2e8f0;
  text-align: right;
  max-width: 95%;
}}

.cover-pillars-preview {{
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}}

.cover-pillar-chip {{
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 10px;
  padding: 12px 14px;
}}

.cover-pillar-chip strong {{
  display: block;
  color: #fda4af;
  font-size: 13px;
  margin-bottom: 4px;
}}

.cover-pillar-chip span {{
  font-size: 12px;
  color: #cbd5e1;
}}

.cover-meta-row {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: rgba(15, 23, 42, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 12px;
  padding: 16px 20px;
}}

.cover-meta-grid {{
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px 24px;
  flex: 1;
}}

.cover-meta-label {{
  display: block;
  font-size: 11px;
  color: #94a3b8;
}}

.cover-meta-val {{
  font-size: 13px;
  font-weight: 700;
  color: #f8fafc;
}}

.cover-qr-box {{
  background: #ffffff;
  padding: 8px;
  border-radius: 10px;
  text-align: center;
  width: 96px;
  flex-shrink: 0;
}}

.cover-qr-box img {{
  width: 76px;
  height: 76px;
  display: block;
  margin: 0 auto;
}}

.cover-qr-box span {{
  display: block;
  color: var(--ink);
  font-size: 9.5px;
  font-weight: 700;
  margin-top: 4px;
}}

/* TOC Section */
.toc-section {{
  page-break-before: always;
  break-before: page;
  padding: 8px 0 24px 0;
}}

.toc-header {{
  text-align: center;
  margin-bottom: 22px;
}}

.toc-badge {{
  display: inline-block;
  background: var(--brand-soft);
  color: var(--brand-dark);
  border: 1px solid var(--brand-border);
  font-size: 12px;
  font-weight: 700;
  padding: 4px 14px;
  border-radius: 999px;
  margin-bottom: 8px;
}}

.toc-grid {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 24px;
}}

.toc-item {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 12px 16px;
  background: #ffffff;
  border: 1px solid var(--border);
  border-radius: 10px;
  text-decoration: none !important;
  color: inherit;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.toc-item:hover {{
  border-color: var(--brand);
  background: var(--brand-soft);
}}

.toc-item-left {{
  display: flex;
  align-items: center;
  gap: 14px;
}}

.toc-num-pill {{
  background: var(--ink);
  color: #ffffff;
  font-size: 12.5px;
  font-weight: 700;
  padding: 5px 12px;
  border-radius: 8px;
  min-width: 44px;
  text-align: center;
  flex-shrink: 0;
  white-space: nowrap;
  overflow-wrap: normal !important;
}}

.toc-item-title {{
  display: block;
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ink);
}}

.toc-item-summary {{
  display: block;
  font-size: 12px;
  color: var(--muted);
  margin-top: 2px;
}}

.toc-tag {{
  font-size: 11px;
  background: var(--surface-alt);
  color: #475569;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--border);
  white-space: nowrap;
  flex-shrink: 0;
  overflow-wrap: normal !important;
}}

/* Native Persian Interactive Skills Tree */
.skills-tree-board {{
  background-color: #f8fafc;
  background-image:
    linear-gradient(to right, rgba(148, 163, 184, 0.14) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148, 163, 184, 0.14) 1px, transparent 1px);
  background-size: 20px 20px;
  border: 1px solid #cbd5e1;
  border-radius: 14px;
  padding: 18px;
  margin: 22px 0;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.tree-board-topbar {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  font-size: 11.5px;
}}

.tree-board-tag {{
  color: var(--brand-dark);
  font-weight: 700;
  font-family: 'Vazirmatn', monospace;
}}

.tree-board-hint {{
  color: var(--muted);
}}

.tree-root-wrap {{
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}}

.tree-root-node {{
  background: #0f172a;
  color: #ffffff;
  font-weight: 700;
  font-size: 13px;
  padding: 10px 22px;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.15);
  text-align: center;
}}

.tree-cols-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  align-items: start;
}}

.tree-col {{
  display: flex;
  flex-direction: column;
  align-items: stretch;
}}

.tree-pillar-node {{
  display: block;
  background: var(--brand-soft);
  border: 1.5px solid #fb7185;
  color: var(--ink) !important;
  font-size: 12px;
  font-weight: 700;
  padding: 10px 10px;
  border-radius: 10px;
  text-align: center;
  text-decoration: none !important;
  min-height: 54px;
}}

.tree-connector-v {{
  width: 2px;
  height: 10px;
  background: #94a3b8;
  margin: 0 auto;
}}

.tree-skills-stack {{
  display: flex;
  flex-direction: column;
  gap: 7px;
}}

.tree-skill-node {{
  display: block;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  color: #1e293b !important;
  font-size: 11.5px;
  font-weight: 500;
  padding: 8px 9px;
  border-radius: 8px;
  text-align: center;
  text-decoration: none !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}}

.tree-skill-node:hover {{
  border-color: var(--brand);
  color: var(--brand-dark) !important;
}}

/* Chapter Container & Header */
.chapter-container {{
  page-break-before: always;
  break-before: page;
  padding-top: 6px;
}}

.chapter-header-banner {{
  background: linear-gradient(135deg, #fff1f2 0%, #f8fafc 100%);
  border: 1px solid var(--brand-border);
  border-right: 6px solid var(--brand);
  border-radius: 12px;
  padding: 20px 22px;
  margin-bottom: 22px;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.chapter-meta-tag {{
  display: inline-block;
  background: var(--brand);
  color: #ffffff;
  font-size: 11.5px;
  font-weight: 700;
  padding: 3px 12px;
  border-radius: 999px;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow-wrap: normal !important;
}}

.chapter-main-title {{
  font-size: 23px;
  color: var(--ink);
  border: none;
  margin: 0 0 6px 0;
  padding: 0;
}}

.chapter-en-sub {{
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 12px;
  color: var(--brand-dark);
  direction: ltr;
  text-align: right;
  margin-bottom: 6px;
}}

.chapter-summary-note {{
  font-size: 13.5px;
  color: #475569;
  margin-bottom: 0;
  text-align: right;
}}

/* Visual Pillar Diagrams */
.visual-diagram-card {{
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 12px;
  padding: 16px;
  margin: 18px 0 24px 0;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.visual-diagram-title {{
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 12px;
  text-align: center;
}}

.diagram-flow-row {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 8px;
}}

.diag-step {{
  flex: 1 1 160px;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 10px 12px;
  text-align: center;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--ink);
}}

.diag-step small {{
  display: block;
  font-weight: 400;
  font-size: 11px;
  color: var(--muted);
  margin-top: 3px;
}}

.diag-step.diag-accent {{
  background: var(--brand-soft);
  border-color: #fb7185;
}}

.diag-step.diag-dark {{
  background: #0f172a;
  color: #ffffff;
  border-color: #0f172a;
}}

.diag-step.diag-dark small {{
  color: #cbd5e1;
}}

.diag-arrow {{
  font-size: 18px;
  font-weight: 700;
  color: var(--brand);
}}

/* Figures & Translation Legend Cards */
.img-figure {{
  margin: 20px 0 24px 0;
  text-align: center;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.img-figure img {{
  width: 100%;
  max-width: 100%;
  height: auto;
  max-height: 440px;
  object-fit: contain;
  border-radius: 10px;
  border: 1px solid #cbd5e1;
  box-shadow: 0 6px 16px -4px rgba(15, 23, 42, 0.08);
}}

.img-caption {{
  font-size: 12px;
  color: var(--muted);
  margin-top: 8px;
}}

.img-translation-card {{
  margin: 12px auto 0 auto;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-right: 4px solid #38bdf8;
  border-radius: 10px;
  padding: 12px 16px;
  text-align: right;
  font-size: 12.5px;
}}

.img-translation-header {{
  font-weight: 700;
  color: #0369a1;
  margin-bottom: 6px;
}}

.img-translation-item {{
  margin-bottom: 5px;
  line-height: 1.8;
  color: var(--text);
}}

/* Callouts */
.callout {{
  margin: 18px 0;
  padding: 14px 18px;
  border-radius: 10px;
  border-right: 5px solid #0284c7;
  background: #f0f9ff;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.callout-header {{
  font-size: 13.5px;
  font-weight: 700;
  margin-bottom: 6px;
  color: #0369a1;
}}

.callout-warning {{
  border-right-color: #f59e0b;
  background: #fffbeb;
}}
.callout-warning .callout-header {{
  color: #b45309;
}}

.callout-local {{
  border-right-color: #10b981;
  background: #ecfdf5;
}}
.callout-local .callout-header {{
  color: #047857;
}}

.callout-important {{
  border-right-color: var(--brand);
  background: var(--brand-soft);
}}
.callout-important .callout-header {{
  color: var(--brand-dark);
}}

.callout p:last-child {{
  margin-bottom: 0;
}}

/* Responsive Tables */
.table-container {{
  margin: 18px 0 24px 0;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  page-break-inside: avoid;
  break-inside: avoid;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
  border: 1px solid var(--border);
  background: #ffffff;
}}

th {{
  background: #0f172a;
  color: #ffffff;
  font-weight: 700;
  padding: 10px 12px;
  text-align: right;
  border-bottom: 2px solid var(--brand);
}}

td {{
  padding: 9px 12px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
  word-wrap: break-word;
  overflow-wrap: break-word;
}}

tr:nth-child(even) td {{
  background: #f8fafc;
}}

/* macOS Dark Developer Code Blocks (Zero Horizontal Overflow) */
.code-block-wrapper {{
  margin: 18px 0;
  border: 1px solid #1e293b;
  border-radius: 10px;
  overflow: hidden;
  background: #0f172a;
  box-shadow: 0 6px 16px -4px rgba(15, 23, 42, 0.16);
  page-break-inside: avoid;
  break-inside: avoid;
  direction: ltr !important;
}}

.code-block-header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #1e293b;
  padding: 7px 14px;
  border-bottom: 1px solid #334155;
  direction: ltr !important;
}}

.code-dots {{
  display: flex;
  gap: 6px;
}}

.dot {{
  width: 9px;
  height: 9px;
  border-radius: 50%;
  display: inline-block;
}}

.dot-red {{ background: #ef4444; }}
.dot-yellow {{ background: #f59e0b; }}
.dot-green {{ background: #10b981; }}

.code-lang-badge {{
  font-family: 'Vazirmatn', 'Segoe UI Emoji', Consolas, monospace;
  font-size: 11px;
  font-weight: 700;
  color: #e2e8f0;
  background: #0f172a;
  padding: 2px 10px;
  border-radius: 6px;
  border: 1px solid #334155;
  direction: rtl;
  white-space: nowrap;
  overflow-wrap: normal !important;
}}

pre, .codehilite {{
  direction: ltr !important;
  text-align: left !important;
  font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace;
  font-size: 12px;
  line-height: 1.6;
  background: #0f172a !important;
  color: #f8fafc !important;
  padding: 14px 16px !important;
  margin: 0 !important;
  white-space: pre-wrap !important;
  word-wrap: break-word !important;
  overflow-wrap: anywhere !important;
  word-break: break-word !important;
  overflow: hidden !important;
}}

code {{
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 11.5px;
  background: #f1f5f9;
  color: #be123c;
  padding: 1px 5px;
  border-radius: 4px;
  border: 1px solid #e2e8f0;
  direction: ltr;
  unicode-bidi: isolate;
  display: inline;
  overflow-wrap: break-word;
}}

pre code {{
  background: none !important;
  color: inherit !important;
  border: none !important;
  padding: 0 !important;
  display: block;
}}

/* Details / Exercises */
details {{
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 12px 16px;
  margin: 14px 0 20px 0;
}}

summary {{
  font-weight: 700;
  color: var(--ink);
  cursor: pointer;
  margin-bottom: 8px;
}}

/* Chapter Footer */
.chapter-footer {{
  margin-top: 28px;
  padding-top: 14px;
  border-top: 1px dashed #cbd5e1;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  page-break-inside: avoid;
  break-inside: avoid;
}}

.back-to-toc {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--surface-alt);
  color: var(--brand-dark) !important;
  font-size: 12px;
  font-weight: 700;
  padding: 6px 14px;
  border-radius: 8px;
  border: 1px solid var(--border);
  white-space: nowrap;
  overflow-wrap: normal !important;
}}

/* Responsive Media Queries (Screen Tablet & Mobile only — keeps A4 print 4-col intact) */
@media screen and (max-width: 900px) {{
  .tree-cols-grid {{
    grid-template-columns: repeat(2, 1fr);
  }}
  .book-shell {{
    margin: 12px;
    padding: 20px;
  }}
}}

@media screen and (max-width: 640px) {{
  body {{
    font-size: 14px;
  }}
  .book-shell {{
    margin: 0;
    border-radius: 0;
    padding: 16px 14px;
  }}
  .cover-page {{
    min-height: auto;
    padding: 28px 18px;
  }}
  .cover-title {{
    font-size: 25px;
  }}
  .cover-pillars-preview,
  .cover-meta-grid,
  .tree-cols-grid {{
    grid-template-columns: 1fr;
  }}
  .toc-item {{
    flex-direction: column;
    align-items: flex-start;
  }}
  .diagram-flow-row {{
    flex-direction: column;
  }}
  .diag-arrow {{
    transform: rotate(-90deg);
  }}
}}

/* Print & PDF Zero-Overflow Rules */
@page {{
  size: A4;
  margin: 14mm 12mm;
}}

@media print {{
  body {{
    background: #ffffff !important;
    font-size: 13.5px;
  }}
  .screen-navbar {{
    display: none !important;
  }}
  .book-shell {{
    max-width: 100% !important;
    margin: 0 !important;
    padding: 0 !important;
    box-shadow: none !important;
    border-radius: 0 !important;
  }}
  .table-container {{
    overflow: visible !important;
  }}
  table {{
    table-layout: fixed;
  }}
  * {{
    -ms-overflow-style: none !important;
    scrollbar-width: none !important;
  }}
  *::-webkit-scrollbar {{
    display: none !important;
    width: 0 !important;
    height: 0 !important;
  }}
}}

{pyg_css}
"""

    cover_html = f"""
<div class="cover-page">
  <div>
    <span class="cover-badge">نسخه جامع و آموزشی فارسی · DeepLearning.AI</span>
    <h1 class="cover-title">نقشه جامع مهارت‌های<br>مهندسی هوش مصنوعی</h1>
    <p class="cover-subtitle">
      راهنمای کامل و عملی توسعه‌دهنده مدرن بر اساس پژوهش رسمی Andrew Ng و تیم DeepLearning.AI<br>
      پوشش کامل ۴ ستون اصلی و ۲۰ مهارت کلیدی از مبانی LLM و ایجنت‌های کدنویسی تا معماری نرم‌افزار و مالکیت محصول
    </p>
  </div>

  <div class="cover-pillars-preview">
    <div class="cover-pillar-chip">
      <strong>ستون اول (۶ مهارت)</strong>
      <span>ساخت و استقرار برنامه‌های هوش مصنوعی</span>
      <span dir="ltr" style="display:block; text-align:right; color:#94a3b8; font-size:11px; margin-top:3px;">LLMs · Grounding · Agents · Evals · Prod · ML</span>
    </div>
    <div class="cover-pillar-chip">
      <strong>ستون دوم (۵ مهارت)</strong>
      <span>مبانی مهندسی نرم‌افزار</span>
      <span dir="ltr" style="display:block; text-align:right; color:#94a3b8; font-size:11px; margin-top:3px;">Full-Stack · Data · Architecture · Security · Scaling</span>
    </div>
    <div class="cover-pillar-chip">
      <strong>ستون سوم (۵ مهارت)</strong>
      <span>کار با ایجنت‌های کدنویسی</span>
      <span dir="ltr" style="display:block; text-align:right; color:#94a3b8; font-size:11px; margin-top:3px;">Workflow · Autonomy · Review · Customization · Foundations</span>
    </div>
    <div class="cover-pillar-chip">
      <strong>ستون چهارم (۴ مهارت)</strong>
      <span>شکل‌دهی به محصول و ساخت</span>
      <span dir="ltr" style="display:block; text-align:right; color:#94a3b8; font-size:11px; margin-top:3px;">Build Loop · Product Sense · Leadership · High Agency</span>
    </div>
  </div>

  <div class="cover-meta-row">
    <div class="cover-meta-grid">
      <div>
        <span class="cover-meta-label">منبع اصلی:</span>
        <span class="cover-meta-val" dir="ltr" style="display:inline-block;">Andrew Ng &amp; DeepLearning.AI (Sep 17, 2026)</span>
      </div>
      <div>
        <span class="cover-meta-label">تنظیم و گردآوری فارسی:</span>
        <span class="cover-meta-val">مهدی حیدرپور — <a href="https://mahdi-hp.ir/" target="_blank" style="color:#fda4af; text-decoration:underline;">mahdi-hp.ir</a></span>
      </div>
      <div>
        <span class="cover-meta-label">تاریخ شمسی (بادصبا):</span>
        <span class="cover-meta-val">{shamsi_date}</span>
      </div>
      <div>
        <span class="cover-meta-label">تاریخ میلادی:</span>
        <span class="cover-meta-val" style="white-space:nowrap;">{greg_date}</span>
      </div>
    </div>
    <div class="cover-qr-box">
      <img src="{qr_main}" alt="QR Code DeepLearning.AI" />
      <span>اسکن منبع اصلی</span>
    </div>
  </div>
</div>
"""

    toc_items_html = ""
    for ch in CHAPTERS_META:
        toc_items_html += f"""
    <a href="#{ch['id']}" class="toc-item">
      <div class="toc-item-left">
        <span class="toc-num-pill">{ch['num']}</span>
        <div>
          <span class="toc-item-title">{ch['title']}</span>
          <span class="toc-item-summary">{ch['summary']}</span>
        </div>
      </div>
      <span class="toc-tag">{ch['category']}</span>
    </a>
"""

    toc_html = f"""
<section class="toc-section" id="table-of-contents">
  <div class="toc-header">
    <span class="toc-badge">فهرست و نقشه درختی</span>
    <h1 style="border:none; margin:4px 0;">فهرست مطالب و نقشه کلان مهارت‌ها</h1>
    <p style="text-align:center; color:#64748b; font-size:13px;">برای پرش مستقیم به هر فصل یا مهارت، روی عنوان آن کلیک کنید.</p>
  </div>
  <div class="toc-grid">
    {toc_items_html}
  </div>
  {build_persian_skills_tree_html()}
</section>
"""

    def highlight_code(code, lang, attrs):
        try:
            lexer = get_lexer_by_name(lang) if lang else TextLexer()
        except Exception:
            lexer = TextLexer()
        formatter = HtmlFormatter(nowrap=True)
        return highlight(code, lexer, formatter)

    md_parser = MarkdownIt('commonmark', {'highlight': highlight_code, 'html': True}).enable('table')

    chapters_html = ""
    for ch in CHAPTERS_META:
        md_path = CHAPTERS_DIR / ch["file"]
        if not md_path.is_file():
            raise FileNotFoundError(f"Missing chapter file: {md_path}")
        raw_md = md_path.read_text(encoding="utf-8")
        proc_md = preprocess_markdown(raw_md)
        # Remove leading H1 so banner renders once cleanly
        proc_md = re.sub(r'^\s*#\s+[^\n]+\n+', '', proc_md)
        body_html = md_parser.render(proc_md)
        soup = BeautifulSoup(body_html, 'html.parser')
        soup = enhance_html(soup)

        diagram_html = build_pillar_diagram_html(ch["id"])

        chapters_html += f"""
<section class="chapter-container" id="{ch['id']}">
  <div class="chapter-header-banner">
    <span class="chapter-meta-tag">فصل {ch['num']} · {ch['category']}</span>
    <h1 class="chapter-main-title">{ch['title']}</h1>
    <div class="chapter-en-sub">{ch['en_title']}</div>
    <p class="chapter-summary-note">{ch['summary']}</p>
  </div>
  {diagram_html}
  <div class="chapter-content">
    {str(soup)}
  </div>
  <div class="chapter-footer">
    <a href="#table-of-contents" class="back-to-toc">🔝 بازگشت به فهرست و نقشه درختی</a>
    <span style="font-size:12px; color:#64748b;">فصل {ch['num']} — AI Engineering Skills Map</span>
  </div>
</section>
"""

    nav_pills = "".join(
        f'<a href="#{ch["id"]}" class="nav-pill">{ch["num"]} · {ch["title"].split(":")[-1].strip()}</a>'
        for ch in CHAPTERS_META
    )

    full_html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>نقشه جامع مهارت‌های مهندسی هوش مصنوعی — DeepLearning.AI</title>
  <style>
{css_styles}
  </style>
</head>
<body>
  <nav class="screen-navbar" aria-label="ناوبری سریع کتاب">
    <div class="screen-navbar-inner">
      <span class="nav-brand">AI Engineering Skills Map (FA)</span>
      <div class="nav-links">
        <a href="#table-of-contents" class="nav-pill">فهرست و نقشه</a>
        {nav_pills}
      </div>
    </div>
  </nav>
  <main class="book-shell">
    {cover_html}
    {toc_html}
    {chapters_html}
  </main>
</body>
</html>
"""

    out_html = BASE_DIR / "book.html"
    out_html.write_text(full_html, encoding="utf-8")
    size_mb = out_html.stat().st_size / (1024 * 1024)
    print(f"book.html sakhte shod! Hajm: {size_mb:.2f} MB")


if __name__ == "__main__":
    build_book()
