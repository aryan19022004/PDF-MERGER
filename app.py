import base64
import logging
import os
import platform
import re
import secrets
import subprocess
import tempfile
import threading
import time
import uuid
import zipfile
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import fitz  # PyMuPDF
import pandas as pd
from flask import Flask, Response, jsonify, render_template, request, send_file
from markupsafe import escape
import json
from seo_data import get_seo_for_path
from pdf2docx import Converter as PDF2Docx
from PIL import Image, ImageOps
from pptx import Presentation
from pptx.util import Inches
from pypdf import PdfReader, PdfWriter
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.utils import secure_filename

# ==========================================
# LOGGING & CONFIGURATION
# ==========================================
logging.basicConfig(
    level=os.environ.get('LOG_LEVEL', 'INFO').upper(),
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
)
logger = logging.getLogger('docbind')

app = Flask(__name__)

# Honor X-Forwarded-* headers when running behind Apache / Nginx reverse proxy
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

_env_secret = os.environ.get('FLASK_SECRET_KEY') or os.environ.get('SECRET_KEY')
if not _env_secret:
    _env_secret = secrets.token_hex(32)
    logger.warning(
        "FLASK_SECRET_KEY is not set; using an ephemeral random key. "
        "Set FLASK_SECRET_KEY in production!"
    )

app.secret_key = _env_secret
max_mb = int(os.environ.get('MAX_CONTENT_LENGTH_MB', '16'))
app.config['MAX_CONTENT_LENGTH'] = max(1, max_mb) * 1024 * 1024
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SESSION_COOKIE_SECURE', 'false').lower() == 'true'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)

# Site & Google AdSense settings (configured via environment variables)
SITE_NAME = os.environ.get('SITE_NAME', 'DocBind').strip() or 'DocBind'
SITE_URL = os.environ.get('SITE_URL', '').strip().rstrip('/')
CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'docbind.pdf@gmail.com').strip() or 'docbind.pdf@gmail.com'
SOCIAL_LINKEDIN = os.environ.get('SOCIAL_LINKEDIN', '#').strip() or '#'
SOCIAL_TWITTER = os.environ.get('SOCIAL_TWITTER', '#').strip() or '#'
SOCIAL_INSTAGRAM = os.environ.get('SOCIAL_INSTAGRAM', '#').strip() or '#'
ADSENSE_CLIENT_ID = os.environ.get('ADSENSE_CLIENT_ID', '').strip()
ADSENSE_PUBLISHER_ID = os.environ.get('ADSENSE_PUBLISHER_ID', '').strip()
GA_MEASUREMENT_ID = os.environ.get('GA_MEASUREMENT_ID', '').strip()

# Guard against decompression bombs in Pillow
Image.MAX_IMAGE_PIXELS = 40_000_000

# Resource safety limits
MAX_PDF_PAGES = int(os.environ.get('MAX_PDF_PAGES', '150'))
LIBREOFFICE_TIMEOUT = int(os.environ.get('LIBREOFFICE_TIMEOUT', '90'))
MAX_EDIT_SESSIONS = int(os.environ.get('MAX_EDIT_SESSIONS', '20'))
EDIT_SESSION_TTL_SECONDS = int(os.environ.get('EDIT_SESSION_TTL_SECONDS', '1800'))
MAX_EXCEL_ROWS = int(os.environ.get('MAX_EXCEL_ROWS', '5000'))
QR_UPLOAD_DIR = os.environ.get('QR_UPLOAD_DIR', os.path.join(tempfile.gettempdir(), 'docbind_qr_files'))
QR_FILE_TTL_HOURS = max(1, int(os.environ.get('QR_FILE_TTL_HOURS', '168')))
QR_MAX_STORAGE_MB = max(20, int(os.environ.get('QR_MAX_STORAGE_MB', '250')))
ALLOWED_QR_IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.webp'}
ALLOWED_QR_PDF_EXTS = {'.pdf'}
QR_TOKEN_RE = re.compile(r'^[A-Za-z0-9_-]{16,40}$')

ALLOWED_IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.tiff', '.tif'}
ALLOWED_WORD_EXTS = {'.doc', '.docx', '.odt', '.rtf'}
ALLOWED_PPT_EXTS = {'.ppt', '.pptx', '.odp'}
ALLOWED_EXCEL_EXTS = {'.xls', '.xlsx', '.csv'}

HEX_COLOR_RE = re.compile(r'^[0-9a-fA-F]{6}$')
ADSENSE_CLIENT_RE = re.compile(r'^ca-pub-\d{10,20}$')
ADSENSE_PUB_RE = re.compile(r'^pub-\d{10,20}$')
GA_ID_RE = re.compile(r'^G-[A-Z0-9]{6,20}$')
FONT_FAMILY_MAP = {
    'helv': 'Helvetica, Arial, sans-serif',
    'helvetica': 'Helvetica, Arial, sans-serif',
    'times': 'Times New Roman, Times, serif',
    'tiro': 'Times New Roman, Times, serif',
    'courier': 'Courier New, Courier, monospace',
    'cour': 'Courier New, Courier, monospace',
}

# Routes listed in sitemap.xml
SITEMAP_PATHS = [
    ('/', '1.0', 'weekly'),
    ('/compress-pdf', '1.0', 'weekly'),
    ('/compress-pdf-to-50kb', '0.9', 'monthly'),
    ('/compress-pdf-to-100kb', '0.9', 'monthly'),
    ('/compress-pdf-to-200kb', '0.9', 'monthly'),
    ('/compress-pdf-to-500kb', '0.9', 'monthly'),
    ('/id-card-to-pdf', '0.95', 'monthly'),
    ('/sign-pdf', '0.95', 'monthly'),
    ('/edit', '0.9', 'monthly'),
    ('/merge', '0.9', 'monthly'),
    ('/split', '0.9', 'monthly'),
    ('/page-number', '0.8', 'monthly'),
    ('/add-pages', '0.8', 'monthly'),
    ('/remove-pages', '0.8', 'monthly'),
    ('/rearrange', '0.8', 'monthly'),
    ('/pdf-to-word', '0.9', 'monthly'),
    ('/word-to-pdf', '0.9', 'monthly'),
    ('/pdf-to-excel', '0.9', 'monthly'),
    ('/excel-to-pdf', '0.8', 'monthly'),
    ('/pdf-to-ppt', '0.8', 'monthly'),
    ('/ppt-to-pdf', '0.8', 'monthly'),
    ('/jpg-to-pdf', '0.9', 'monthly'),
    ('/pdf-to-jpg', '0.9', 'monthly'),
    ('/pdf-to-ocr', '0.8', 'monthly'),
    ('/ocr-to-pdf', '0.8', 'monthly'),
    ('/protect-pdf', '0.8', 'monthly'),
    ('/unprotect-pdf', '0.8', 'monthly'),
    ('/watermark', '0.8', 'monthly'),
    ('/qr-code-generator', '0.95', 'weekly'),
    ('/qr-code-reader', '0.95', 'weekly'),
    ('/whatsapp-qr-code-generator', '0.9', 'monthly'),
    ('/instagram-qr-code-generator', '0.9', 'monthly'),
    ('/youtube-qr-code-generator', '0.9', 'monthly'),
    ('/upi-qr-code-generator', '0.9', 'monthly'),
    ('/wifi-qr-code-generator', '0.85', 'monthly'),
    ('/image-to-qr-code', '0.85', 'monthly'),
    ('/pdf-to-qr-code', '0.85', 'monthly'),
    ('/google-form-qr-code-generator', '0.85', 'monthly'),
    ('/about', '0.5', 'yearly'),
    ('/contact', '0.5', 'yearly'),
    ('/privacy-policy', '0.4', 'yearly'),
    ('/terms', '0.4', 'yearly'),
    ('/disclaimer', '0.4', 'yearly'),
]


def _build_json_ld(path, seo, base_url):
    """Build valid Schema.org JSON-LD graph for Google rich results."""
    canonical = f"{base_url}{path}" if path != '/' else f"{base_url}/"
    logo_url = f"{base_url}/static/favicon.png"
    graph = []

    if path == '/':
        same_as = [u for u in (SOCIAL_LINKEDIN, SOCIAL_TWITTER, SOCIAL_INSTAGRAM) if u.startswith(('http://', 'https://'))]
        org = {
            '@type': 'Organization',
            'name': SITE_NAME,
            'url': f"{base_url}/",
            'logo': logo_url,
            'email': CONTACT_EMAIL,
        }
        if same_as:
            org['sameAs'] = same_as
        graph.append(org)
        graph.append({
            '@type': 'WebSite',
            'name': SITE_NAME,
            'url': f"{base_url}/",
            'description': seo.get('description', ''),
        })
        featured_tools = [
            ('Compress PDF (Exact KB)', f'{base_url}/compress-pdf'),
            ('ID Card to A4 PDF', f'{base_url}/id-card-to-pdf'),
            ('Free QR Code Generator', f'{base_url}/qr-code-generator'),
            ('Free QR Code Reader & Scanner', f'{base_url}/qr-code-reader'),
            ('WhatsApp QR Code Generator', f'{base_url}/whatsapp-qr-code-generator'),
            ('UPI QR Code Generator', f'{base_url}/upi-qr-code-generator'),
            ('Sign PDF (e-Sign)', f'{base_url}/sign-pdf'),
            ('Edit PDF', f'{base_url}/edit'),
            ('Merge PDF', f'{base_url}/merge'),
            ('Split PDF', f'{base_url}/split'),
            ('PDF to Word', f'{base_url}/pdf-to-word'),
        ]
        graph.append({
            '@type': 'ItemList',
            'name': f'{SITE_NAME} Featured Online Tools',
            'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'name': label, 'url': url}
                for i, (label, url) in enumerate(featured_tools)
            ],
        })
    elif seo.get('category'):
        graph.append({
            '@type': 'WebApplication',
            'name': f"{seo.get('name', SITE_NAME)} - {SITE_NAME}",
            'url': canonical,
            'description': seo.get('description', ''),
            'applicationCategory': seo.get('category', 'UtilitiesApplication'),
            'operatingSystem': 'All',
            'browserRequirements': 'Requires a modern web browser with JavaScript enabled',
            'offers': {
                '@type': 'Offer',
                'price': '0',
                'priceCurrency': 'USD',
            },
        })
        graph.append({
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f"{base_url}/"},
                {'@type': 'ListItem', 'position': 2, 'name': seo.get('name', ''), 'item': canonical},
            ],
        })
        if seo.get('how_to'):
            graph.append({
                '@type': 'HowTo',
                'name': f"How to use {seo.get('name', '')} online",
                'description': seo.get('description', ''),
                'step': [
                    {'@type': 'HowToStep', 'position': i + 1, 'text': step}
                    for i, step in enumerate(seo['how_to'])
                ],
            })

    if seo.get('faqs'):
        graph.append({
            '@type': 'FAQPage',
            'mainEntity': [
                {
                    '@type': 'Question',
                    'name': q,
                    'acceptedAnswer': {'@type': 'Answer', 'text': a},
                }
                for q, a in seo['faqs']
            ],
        })

    if not graph:
        return ''
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)


@app.context_processor
def inject_site_globals():
    valid_client = ADSENSE_CLIENT_ID if ADSENSE_CLIENT_RE.match(ADSENSE_CLIENT_ID) else ''
    valid_ga_id = GA_MEASUREMENT_ID if GA_ID_RE.match(GA_MEASUREMENT_ID) else ''
    base_url = get_base_url()
    req_path = request.path or '/'
    seo = get_seo_for_path(req_path)
    canonical_url = f"{base_url}{req_path}" if req_path != '/' else f"{base_url}/"
    og_image_url = f"{base_url}/static/favicon.png"
    seo_json_ld = _build_json_ld(req_path, seo, base_url)
    return {
        'site_name': SITE_NAME,
        'contact_email': CONTACT_EMAIL,
        'social_linkedin': SOCIAL_LINKEDIN,
        'social_twitter': SOCIAL_TWITTER,
        'social_instagram': SOCIAL_INSTAGRAM,
        'adsense_client': valid_client,
        'ga_measurement_id': valid_ga_id,
        'current_year': datetime.now(timezone.utc).year,
        'max_upload_mb': max_mb,
        'seo': seo,
        'canonical_url': canonical_url,
        'og_image_url': og_image_url,
        'seo_json_ld': seo_json_ld,
    }


# ==========================================
# SECURITY HEADERS & ERROR HANDLERS
# ==========================================
@app.after_request
def apply_security_headers(response):
    response.headers.setdefault('X-Content-Type-Options', 'nosniff')
    response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
    response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    response.headers.setdefault('X-XSS-Protection', '1; mode=block')
    return response


@app.errorhandler(413)
def handle_file_too_large(_error):
    return jsonify({'error': f'File too large. Maximum allowed size is {max_mb} MB.'}), 413


@app.errorhandler(500)
def handle_internal_error(error):
    logger.exception("Unhandled server error: %s", error)
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    return 'Internal Server Error', 500


# ==========================================
# FILE, PDF & LIBREOFFICE HELPERS
# ==========================================
def get_base_url():
    if SITE_URL:
        return SITE_URL
    return request.url_root.rstrip('/')


def safe_upload_name(filename, default='document.pdf'):
    cleaned = secure_filename(os.path.basename(filename or ''))
    return cleaned if cleaned else default


def has_extension(filename, allowed_exts):
    ext = os.path.splitext(filename or '')[1].lower()
    return ext in allowed_exts


def unique_temp_path(tmpdir, original_filename, forced_ext=None):
    ext = forced_ext if forced_ext is not None else os.path.splitext(original_filename or '')[1].lower()
    if not re.match(r'^\.[a-z0-9]{1,10}$', ext):
        ext = ''
    return os.path.join(tmpdir, f"{uuid.uuid4().hex}{ext}")


def unique_zip_name(name, used_names):
    safe = safe_upload_name(name, 'file.bin')
    if safe not in used_names:
        used_names.add(safe)
        return safe
    stem, ext = os.path.splitext(safe)
    counter = 2
    while f"{stem}_{counter}{ext}" in used_names:
        counter += 1
    final = f"{stem}_{counter}{ext}"
    used_names.add(final)
    return final


def sanitize_inline_html(raw_html, fallback_text):
    """Allow only simple formatting tags (b, i, u, strong, em, br); escape everything else."""
    source = raw_html if isinstance(raw_html, str) and raw_html else str(fallback_text or '')
    escaped = str(escape(source))
    for tag in ('b', 'i', 'u', 'strong', 'em'):
        escaped = re.sub(rf'&lt;{tag}&gt;', f'<{tag}>', escaped, flags=re.IGNORECASE)
        escaped = re.sub(rf'&lt;/{tag}&gt;', f'</{tag}>', escaped, flags=re.IGNORECASE)
    escaped = re.sub(r'&lt;br\s*/?&gt;', '<br>', escaped, flags=re.IGNORECASE)
    return escaped


def parse_page_range(range_str, total_pages):
    """
    Parses a string like '1-3, 5, 7-9' into a sorted list of 0-based page indices.
    If range_str is empty or None, returns all pages.
    """
    if not range_str or not str(range_str).strip():
        return list(range(total_pages))

    pages = set()
    parts = str(range_str).replace(' ', '').split(',')

    for part in parts:
        if not part:
            continue
        if '-' in part:
            bounds = part.split('-')
            if len(bounds) != 2 or not bounds[0] or not bounds[1]:
                raise ValueError("Invalid range format. Use numbers, commas, and dashes (e.g. 1-3, 5).")
            try:
                start = int(bounds[0]) - 1
                end = int(bounds[1]) - 1
            except ValueError:
                raise ValueError("Invalid range format. Use numbers, commas, and dashes (e.g. 1-3, 5).")

            if start > end:
                raise ValueError("Range start cannot be greater than range end.")

            start = max(0, start)
            end = min(total_pages - 1, end)
            if start <= end:
                pages.update(range(start, end + 1))
        else:
            try:
                page = int(part) - 1
            except ValueError:
                raise ValueError("Invalid range format. Use numbers, commas, and dashes (e.g. 1-3, 5).")
            if 0 <= page < total_pages:
                pages.add(page)

    return sorted(pages)


def convert_with_libreoffice(input_path, outdir, timeout=LIBREOFFICE_TIMEOUT):
    """Runs headless LibreOffice with an isolated user profile and strict timeout."""
    with tempfile.TemporaryDirectory() as profile_dir:
        profile_uri = Path(profile_dir).as_uri()
        cmd = [
            'libreoffice',
            f'-env:UserInstallation={profile_uri}',
            '--headless',
            '--nologo',
            '--nolockcheck',
            '--nodefault',
            '--convert-to', 'pdf',
            '--outdir', outdir,
            input_path,
        ]
        result = subprocess.run(
            cmd,
            check=True,
            timeout=timeout,
            capture_output=True,
            text=True,
        )
        expected_pdf = os.path.join(outdir, os.path.splitext(os.path.basename(input_path))[0] + '.pdf')
        if not os.path.isfile(expected_pdf):
            logger.error("LibreOffice did not produce output. stderr=%s", result.stderr[:500])
            raise RuntimeError("Conversion produced no output PDF.")
        return expected_pdf


def serve_converted_files(outputs, zip_name):
    if not outputs:
        return jsonify({'error': 'No valid files were converted.'}), 400
    if len(outputs) == 1:
        out_io = BytesIO(outputs[0][1])
        return send_file(out_io, as_attachment=True, download_name=safe_upload_name(outputs[0][0], 'converted.bin'))
    zip_buffer = BytesIO()
    used_names = set()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for fname, b_content in outputs:
            zipf.writestr(unique_zip_name(fname, used_names), b_content)
    zip_buffer.seek(0)
    return send_file(
        zip_buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=safe_upload_name(zip_name, 'converted_files.zip'),
    )


# ==========================================
# EDIT SESSIONS (BOUNDED & TTL-CLEANED)
# ==========================================
EDIT_SESSIONS = {}
EDIT_LOCK = threading.Lock()


def _close_session_doc(entry):
    doc = entry.get('doc') if entry else None
    if doc is not None:
        try:
            doc.close()
        except Exception:
            pass


def cleanup_edit_sessions():
    now = time.time()
    with EDIT_LOCK:
        expired = [
            sid for sid, entry in EDIT_SESSIONS.items()
            if (now - entry.get('last_access', now)) > EDIT_SESSION_TTL_SECONDS
        ]
        for sid in expired:
            _close_session_doc(EDIT_SESSIONS.pop(sid, None))

        if len(EDIT_SESSIONS) > MAX_EDIT_SESSIONS:
            oldest = sorted(EDIT_SESSIONS.items(), key=lambda kv: kv[1].get('last_access', 0))
            for sid, _entry in oldest[: len(EDIT_SESSIONS) - MAX_EDIT_SESSIONS]:
                _close_session_doc(EDIT_SESSIONS.pop(sid, None))


def get_edit_session(session_id):
    cleanup_edit_sessions()
    with EDIT_LOCK:
        entry = EDIT_SESSIONS.get(session_id)
        if entry:
            entry['last_access'] = time.time()
        return entry


# ==========================================
# HEALTH, SEO & ADSENSE ROUTES
# ==========================================
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'}), 200


@app.route('/ads.txt', methods=['GET'])
def ads_txt():
    pub_id = ADSENSE_PUBLISHER_ID
    if not pub_id and ADSENSE_CLIENT_RE.match(ADSENSE_CLIENT_ID):
        pub_id = ADSENSE_CLIENT_ID.removeprefix('ca-')
    if pub_id and ADSENSE_PUB_RE.match(pub_id):
        body = f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
    else:
        body = "# Configure ADSENSE_PUBLISHER_ID (e.g. pub-XXXXXXXXXXXXXXXX) after AdSense approval.\n"
    return Response(body, mimetype='text/plain')


@app.route('/robots.txt', methods=['GET'])
def robots_txt():
    base = get_base_url()
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        "Disallow: /q/\n"
        "Disallow: /qr-file/\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )
    return Response(body, mimetype='text/plain')


@app.route('/site.webmanifest', methods=['GET'])
def site_webmanifest():
    manifest = {
        'name': f"{SITE_NAME} - Free Online PDF Tools",
        'short_name': SITE_NAME,
        'start_url': '/',
        'display': 'standalone',
        'background_color': '#eef2ff',
        'theme_color': '#4f46e5',
        'icons': [
            {'src': '/static/favicon.png', 'sizes': '192x192', 'type': 'image/png'},
        ],
    }
    return Response(json.dumps(manifest), mimetype='application/manifest+json')


@app.route('/sitemap.xml', methods=['GET'])
def sitemap_xml():
    base = get_base_url()
    lastmod = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    url_entries = []
    for path, priority, changefreq in SITEMAP_PATHS:
        loc = xml_escape(f"{base}{path}")
        url_entries.append(
            f"  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{changefreq}</changefreq>\n"
            f"    <priority>{priority}</priority>\n"
            f"  </url>"
        )
    xml_body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(url_entries)
        + '\n</urlset>\n'
    )
    return Response(xml_body, mimetype='application/xml')


# ==========================================
# POLICY & INFO PAGES (REQUIRED FOR ADSENSE)
# ==========================================
@app.route('/about')
def about_page():
    return render_template('about.html')


@app.route('/contact')
def contact_page():
    return render_template('contact.html')


@app.route('/privacy-policy')
def privacy_policy_page():
    return render_template('privacy_policy.html')


@app.route('/terms')
def terms_page():
    return render_template('terms.html')


@app.route('/disclaimer')
def disclaimer_page():
    return render_template('disclaimer.html')


# ==========================================
# TOOL PAGE ROUTES
# ==========================================
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/merge')
def merge_page():
    return render_template('merge.html')


@app.route('/compress-pdf')
def compress_pdf_page():
    return render_template('compress_pdf.html', default_target_kb=200)


@app.route('/compress-pdf-to-50kb')
def compress_pdf_50kb_page():
    return render_template('compress_pdf.html', default_target_kb=50)


@app.route('/compress-pdf-to-100kb')
def compress_pdf_100kb_page():
    return render_template('compress_pdf.html', default_target_kb=100)


@app.route('/compress-pdf-to-200kb')
def compress_pdf_200kb_page():
    return render_template('compress_pdf.html', default_target_kb=200)


@app.route('/compress-pdf-to-500kb')
def compress_pdf_500kb_page():
    return render_template('compress_pdf.html', default_target_kb=500)


@app.route('/id-card-to-pdf')
def id_card_to_pdf_page():
    return render_template('id_card_to_pdf.html')


@app.route('/sign-pdf')
def sign_pdf_page():
    return render_template('sign_pdf.html')


@app.route('/split', methods=['GET', 'POST'])
def split_page():
    if request.method == 'POST':
        file = request.files.get('pdf_file')
        if not file or not file.filename:
            return jsonify({'error': 'No file selected'}), 400
        if not has_extension(file.filename, {'.pdf'}):
            return jsonify({'error': 'Please upload a valid PDF file.'}), 400

        try:
            reader = PdfReader(file)
            total_pages = len(reader.pages)
            if total_pages == 0:
                return jsonify({'error': 'The PDF has no pages.'}), 400

            pages_str = request.form.get('pages', '').strip()
            safe_name = safe_upload_name(file.filename, 'document.pdf')
            stem = os.path.splitext(safe_name)[0]

            if pages_str:
                selected_pages = parse_page_range(pages_str, total_pages)
                if not selected_pages:
                    return jsonify({'error': 'No valid pages matched the provided range.'}), 400
                writer = PdfWriter()
                for p in selected_pages:
                    writer.add_page(reader.pages[p])

                output_pdf = BytesIO()
                writer.write(output_pdf)
                output_pdf.seek(0)
                return send_file(
                    output_pdf,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name=f"split_{safe_name}",
                )

            if total_pages > MAX_PDF_PAGES:
                return jsonify({'error': f'PDF exceeds max limit of {MAX_PDF_PAGES} pages for individual splitting.'}), 400

            outputs = []
            for p in range(total_pages):
                writer = PdfWriter()
                writer.add_page(reader.pages[p])
                out_io = BytesIO()
                writer.write(out_io)
                outputs.append((f"page_{p + 1}.pdf", out_io.getvalue()))

            return serve_converted_files(outputs, f"split_{stem}.zip")
        except ValueError as exc:
            return jsonify({'error': str(exc)}), 400
        except Exception as exc:
            logger.exception("Split failed: %s", exc)
            return jsonify({'error': 'Failed to split PDF. Ensure the file is a valid, unencrypted PDF.'}), 400

    return render_template('split.html')


@app.route('/edit')
def edit_page():
    return render_template('edit.html')


@app.route('/pdf-to-excel')
def pdf_to_excel():
    return render_template('pdf_to_excel.html')


@app.route('/excel-to-pdf')
def excel_to_pdf():
    return render_template('excel_to_pdf.html')


@app.route('/pdf-to-word')
def pdf_to_word():
    return render_template('pdf_to_word.html')


@app.route('/word-to-pdf')
def word_to_pdf():
    return render_template('word_to_pdf.html')


@app.route('/pdf-to-ppt')
def pdf_to_ppt():
    return render_template('pdf_to_ppt.html')


@app.route('/ppt-to-pdf')
def ppt_to_pdf():
    return render_template('ppt_to_pdf.html')


@app.route('/jpg-to-pdf')
def jpg_to_pdf():
    return render_template('jpg_to_pdf.html')


@app.route('/pdf-to-jpg')
def pdf_to_jpg():
    return render_template('pdf_to_jpg.html')


@app.route('/protect-pdf')
def protect_pdf():
    return render_template('protect_pdf.html')


@app.route('/unprotect-pdf')
def unprotect_pdf():
    return render_template('unprotect_pdf.html')


@app.route('/pdf-to-ocr')
def pdf_to_ocr():
    return render_template('pdf_to_ocr.html')


@app.route('/ocr-to-pdf')
def ocr_to_pdf():
    return render_template('ocr_to_pdf.html')


@app.route('/watermark')
def watermark_page():
    return render_template('watermark.html')


@app.route('/remove-pages')
def remove_pages_page():
    return render_template('remove_pages.html')


@app.route('/add-pages')
def add_pages_page():
    return render_template('add_pages.html')


@app.route('/rearrange')
def rearrange_page():
    return render_template('rearrange.html')


@app.route('/page-number')
def page_number():
    return render_template('page_number.html')


# ==========================================
# QR CODE GENERATOR ROUTES & TEMP HOSTING
# ==========================================
QR_SUBTITLES = {
    'url': 'Create & customize free QR codes for URLs, WhatsApp, Instagram, YouTube, UPI, Wi-Fi, Maps, Google Forms, Images & PDFs. Download crisp PNG, SVG, JPEG or WEBP.',
    'whatsapp': 'Generate a free WhatsApp click-to-chat QR code with your country code, phone number, and optional pre-filled message.',
    'instagram': 'Turn your Instagram @username, profile, post, or Reel link into a clean scannable QR code with optional logo.',
    'youtube': 'Create a custom YouTube QR code for your channel, video, Shorts, or playlist in seconds — free and no watermark.',
    'upi': 'Generate a static UPI payment QR code for Google Pay, PhonePe, Paytm & BHIM directly in your browser.',
    'wifi': 'Create a Wi-Fi QR code so guests and customers connect instantly without typing long passwords. Processed 100% locally.',
    'image': 'Upload a JPG/PNG/WEBP image or paste an image URL to generate a scannable QR code immediately.',
    'pdf': 'Upload a PDF (menu, brochure, resume, notes) or paste a PDF link to turn it into a scannable QR code.',
    'google_form': 'Convert any Google Form link into a print-ready QR code for events, classrooms, registrations & surveys.',
}


@app.route('/qr-code-generator')
def qr_code_generator_page():
    return render_template('qr_code.html', default_qr_type='url', qr_subtitle=QR_SUBTITLES['url'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/qr-code-reader')
@app.route('/qr-scanner')
def qr_code_reader_page():
    return render_template('qr_reader.html')


@app.route('/whatsapp-qr-code-generator')
def whatsapp_qr_page():
    return render_template('qr_code.html', default_qr_type='whatsapp', qr_subtitle=QR_SUBTITLES['whatsapp'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/instagram-qr-code-generator')
def instagram_qr_page():
    return render_template('qr_code.html', default_qr_type='instagram', qr_subtitle=QR_SUBTITLES['instagram'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/youtube-qr-code-generator')
def youtube_qr_page():
    return render_template('qr_code.html', default_qr_type='youtube', qr_subtitle=QR_SUBTITLES['youtube'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/upi-qr-code-generator')
def upi_qr_page():
    return render_template('qr_code.html', default_qr_type='upi', qr_subtitle=QR_SUBTITLES['upi'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/wifi-qr-code-generator')
def wifi_qr_page():
    return render_template('qr_code.html', default_qr_type='wifi', qr_subtitle=QR_SUBTITLES['wifi'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/image-to-qr-code')
def image_to_qr_page():
    return render_template('qr_code.html', default_qr_type='image', qr_subtitle=QR_SUBTITLES['image'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/pdf-to-qr-code')
def pdf_to_qr_page():
    return render_template('qr_code.html', default_qr_type='pdf', qr_subtitle=QR_SUBTITLES['pdf'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


@app.route('/google-form-qr-code-generator')
def google_form_qr_page():
    return render_template('qr_code.html', default_qr_type='google_form', qr_subtitle=QR_SUBTITLES['google_form'], qr_ttl_days=max(1, QR_FILE_TTL_HOURS // 24))


def _format_size_label(num_bytes):
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _cleanup_qr_files():
    try:
        os.makedirs(QR_UPLOAD_DIR, exist_ok=True)
    except OSError:
        return
    now = time.time()
    ttl_seconds = QR_FILE_TTL_HOURS * 3600
    entries = []
    for fname in os.listdir(QR_UPLOAD_DIR):
        if not fname.endswith('.json'):
            continue
        meta_path = os.path.join(QR_UPLOAD_DIR, fname)
        try:
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            stored_path = os.path.join(QR_UPLOAD_DIR, os.path.basename(meta.get('stored_name', '')))
            created_at = float(meta.get('created_at', 0))
            size_bytes = int(meta.get('size_bytes', 0))
            if (now - created_at) > ttl_seconds or not os.path.isfile(stored_path):
                if os.path.isfile(stored_path):
                    os.remove(stored_path)
                os.remove(meta_path)
            else:
                entries.append((created_at, size_bytes, meta_path, stored_path))
        except Exception:
            try:
                os.remove(meta_path)
            except OSError:
                pass

    # Enforce total storage ceiling (evict oldest first)
    max_bytes = QR_MAX_STORAGE_MB * 1024 * 1024
    total_bytes = sum(e[1] for e in entries)
    if total_bytes > max_bytes:
        entries.sort(key=lambda e: e[0])
        for _created, sz, meta_path, stored_path in entries:
            if total_bytes <= max_bytes:
                break
            for p in (stored_path, meta_path):
                try:
                    if os.path.isfile(p):
                        os.remove(p)
                except OSError:
                    pass
            total_bytes -= sz


def _load_qr_meta(token):
    if not QR_TOKEN_RE.match(token or ''):
        return None, None
    _cleanup_qr_files()
    meta_path = os.path.join(QR_UPLOAD_DIR, f"{token}.json")
    if not os.path.isfile(meta_path):
        return None, None
    try:
        with open(meta_path, 'r', encoding='utf-8') as f:
            meta = json.load(f)
        stored_name = os.path.basename(meta.get('stored_name', ''))
        stored_path = os.path.join(QR_UPLOAD_DIR, stored_name)
        if not os.path.isfile(stored_path):
            return None, None
        return meta, stored_path
    except Exception:
        return None, None


@app.route('/api/qr-upload', methods=['POST'])
def api_qr_upload():
    file = request.files.get('file')
    kind = (request.form.get('kind') or '').strip().lower()
    if not file or not file.filename:
        return jsonify({'error': 'Please choose a file to upload.'}), 400
    if kind not in ('image', 'pdf'):
        return jsonify({'error': 'Invalid file category.'}), 400

    allowed = ALLOWED_QR_IMAGE_EXTS if kind == 'image' else ALLOWED_QR_PDF_EXTS
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        expected = 'JPG, PNG, or WEBP image' if kind == 'image' else 'PDF file'
        return jsonify({'error': f'Please upload a valid {expected}.'}), 400

    _cleanup_qr_files()
    os.makedirs(QR_UPLOAD_DIR, exist_ok=True)
    token = secrets.token_urlsafe(16)
    safe_orig = safe_upload_name(file.filename, f'file{ext}')
    stored_name = f"{token}{ext}"
    stored_path = os.path.join(QR_UPLOAD_DIR, stored_name)

    file.save(stored_path)
    size_bytes = os.path.getsize(stored_path)
    if size_bytes == 0:
        os.remove(stored_path)
        return jsonify({'error': 'Uploaded file is empty.'}), 400

    mimetype_map = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.webp': 'image/webp',
        '.pdf': 'application/pdf',
    }
    meta = {
        'token': token,
        'kind': kind,
        'original_name': safe_orig,
        'stored_name': stored_name,
        'mimetype': mimetype_map.get(ext, 'application/octet-stream'),
        'size_bytes': size_bytes,
        'size_label': _format_size_label(size_bytes),
        'created_at': time.time(),
    }
    meta_path = os.path.join(QR_UPLOAD_DIR, f"{token}.json")
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f)

    share_url = f"{get_base_url()}/q/{token}"
    return jsonify({
        'token': token,
        'url': share_url,
        'original_name': safe_orig,
        'size_label': meta['size_label'],
        'ttl_days': max(1, QR_FILE_TTL_HOURS // 24),
    })


@app.route('/q/<token>')
def qr_viewer_page(token):
    meta, _stored_path = _load_qr_meta(token)
    if not meta:
        resp = Response(
            render_template(
                'qr_viewer.html',
                token='',
                file_meta={'original_name': 'File Expired or Not Found', 'kind': 'missing', 'size_label': '0 B'},
                ttl_days=max(1, QR_FILE_TTL_HOURS // 24),
            ),
            status=404,
            mimetype='text/html',
        )
        resp.headers['X-Robots-Tag'] = 'noindex, nofollow'
        return resp
    resp = Response(
        render_template('qr_viewer.html', token=token, file_meta=meta, ttl_days=max(1, QR_FILE_TTL_HOURS // 24)),
        mimetype='text/html',
    )
    resp.headers['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


@app.route('/qr-file/<token>')
def qr_raw_file(token):
    meta, stored_path = _load_qr_meta(token)
    if not meta or not stored_path:
        return jsonify({'error': 'File expired or not found.'}), 404
    as_dl = request.args.get('dl') == '1'
    resp = send_file(
        stored_path,
        mimetype=meta.get('mimetype', 'application/octet-stream'),
        as_attachment=as_dl,
        download_name=safe_upload_name(meta.get('original_name', 'file')),
    )
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Robots-Tag'] = 'noindex, nofollow'
    return resp


# ==========================================
# TOOL API ENDPOINTS
# ==========================================
def _save_optimized_pdf(doc):
    """Strip unused metadata/fonts and save with maximum lossless PDF compression."""
    try:
        doc.subset_fonts()
    except Exception:
        pass
    try:
        doc.set_metadata({})
        doc.del_xml_metadata()
    except Exception:
        pass
    out_buf = BytesIO()
    doc.save(
        out_buf,
        garbage=4,
        deflate=True,
        deflate_images=True,
        deflate_fonts=True,
        clean=True,
    )
    return out_buf.getvalue()


def _recompress_pdf_images(pdf_bytes, max_dim, quality):
    """Re-encode embedded images inside a PDF while keeping vector text sharp."""
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    try:
        done_xrefs = set()
        replaced_any = False
        for page in doc:
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                if xref in done_xrefs:
                    continue
                done_xrefs.add(xref)
                try:
                    pix = fitz.Pixmap(doc, xref)
                    if pix.width < 16 or pix.height < 16:
                        pix = None
                        continue
                    # Flatten alpha or convert CMYK/other colorspaces to RGB
                    if pix.n - pix.alpha != 3 or pix.alpha:
                        rgb_pix = fitz.Pixmap(fitz.csRGB, pix)
                        pix = rgb_pix

                    pil_img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
                    pix = None

                    with pil_img:
                        w, h = pil_img.size
                        longest = max(w, h)
                        if longest > max_dim:
                            scale = max_dim / float(longest)
                            new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
                            pil_img = pil_img.resize(new_size, Image.Resampling.LANCZOS)

                        img_buf = BytesIO()
                        pil_img.save(img_buf, format='JPEG', quality=quality, optimize=True)
                        jpeg_bytes = img_buf.getvalue()

                    page.replace_image(xref, stream=jpeg_bytes)
                    replaced_any = True
                except Exception:
                    continue

        if not replaced_any:
            return pdf_bytes
        return _save_optimized_pdf(doc)
    finally:
        doc.close()


def _rasterize_compress_pdf(pdf_bytes, dpi, quality, grayscale=False):
    """Fallback: rasterize pages to readable JPEG PDF (never drops below readable DPI)."""
    src = fitz.open(stream=pdf_bytes, filetype='pdf')
    dst = fitz.open()
    try:
        zoom = dpi / 72.0
        matrix = fitz.Matrix(zoom, zoom)
        cs = fitz.csGRAY if grayscale else fitz.csRGB
        for page in src:
            rect = page.rect
            pix = page.get_pixmap(matrix=matrix, colorspace=cs, alpha=False)
            mode = 'L' if grayscale else 'RGB'
            pil_img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
            pix = None

            with pil_img:
                img_buf = BytesIO()
                pil_img.save(img_buf, format='JPEG', quality=quality, optimize=True)
                jpeg_bytes = img_buf.getvalue()

            new_page = dst.new_page(width=rect.width, height=rect.height)
            new_page.insert_image(rect, stream=jpeg_bytes)

        out_buf = BytesIO()
        dst.save(out_buf, garbage=4, deflate=True)
        return out_buf.getvalue()
    finally:
        dst.close()
        src.close()


def compress_pdf_to_target(pdf_bytes, target_bytes, allow_aggressive=False):
    """
    Multi-pass compressor aiming for <= target_bytes while keeping text razor-sharp.
    Never converts pure vector-text PDFs into blurry low-DPI JPEGs unless explicitly allowed.
    """
    best_bytes = pdf_bytes

    # Pass 1: Analyze PDF + lossless optimization (subset fonts + strip metadata + deflate)
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    try:
        page_count = len(doc)
        if page_count == 0:
            raise ValueError('PDF has no pages.')
        if page_count > MAX_PDF_PAGES:
            raise ValueError(f'PDF exceeds maximum limit of {MAX_PDF_PAGES} pages.')

        total_text_chars = 0
        total_images = 0
        for page in doc:
            total_text_chars += len(page.get_text('text').strip())
            total_images += len(page.get_images(full=False))

        is_text_heavy = total_text_chars >= 200 and total_images <= page_count
        lossless_bytes = _save_optimized_pdf(doc)
    finally:
        doc.close()

    if len(lossless_bytes) < len(best_bytes):
        best_bytes = lossless_bytes

    if len(best_bytes) <= target_bytes:
        return best_bytes, True, 'lossless', ''

    # Pass 2: Progressive embedded image compression (keeps vector text 100% crisp!)
    if total_images > 0:
        image_profiles = [
            (1800, 82),
            (1500, 74),
            (1300, 66),
            (1100, 58),
            (960, 50),
            (840, 44),
        ]
        for max_dim, quality in image_profiles:
            candidate = _recompress_pdf_images(pdf_bytes, max_dim=max_dim, quality=quality)
            if len(candidate) < len(best_bytes):
                best_bytes = candidate
            if len(candidate) <= target_bytes:
                return candidate, True, f'smart-image (q={quality})', ''

    # Protect text-heavy PDFs from turning into blurry rasterized images
    if is_text_heavy and not allow_aggressive:
        return best_bytes, False, 'vector-preserved', 'text-preserved'

    # Pass 3: Readable rasterization fallback (scanned/image-heavy PDFs, or opt-in aggressive mode)
    if page_count <= 40:
        raster_profiles = [
            (150, 72, False),
            (130, 62, False),
            (115, 52, False),
            (110, 48, True),
            (96, 40, True),
        ]
        for dpi, quality, grayscale in raster_profiles:
            candidate = _rasterize_compress_pdf(pdf_bytes, dpi=dpi, quality=quality, grayscale=grayscale)
            if len(candidate) < len(best_bytes):
                best_bytes = candidate
            if len(candidate) <= target_bytes:
                mode_label = 'gray' if grayscale else 'color'
                return candidate, True, f'raster ({dpi}dpi, {mode_label})', ''

    note = 'text-preserved' if is_text_heavy and not allow_aggressive else ''
    return best_bytes, (len(best_bytes) <= target_bytes), 'best-effort', note


@app.route('/api/compress-pdf', methods=['POST'])
def api_compress_pdf():
    file = request.files.get('pdf_file')
    if not file or not file.filename:
        return jsonify({'error': 'Please upload a PDF file.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    try:
        target_kb = int(request.form.get('target_kb', 200))
    except (TypeError, ValueError):
        return jsonify({'error': 'Target KB must be a valid whole number.'}), 400

    if not (10 <= target_kb <= max_mb * 1024):
        return jsonify({'error': f'Target size must be between 10 KB and {max_mb * 1024} KB.'}), 400

    allow_aggressive = str(request.form.get('aggressive', '')).lower() in ('true', '1', 'on', 'yes')

    pdf_bytes = file.read()
    if not pdf_bytes:
        return jsonify({'error': 'Uploaded file is empty.'}), 400

    # Quick validity check before compression
    test_doc = None
    try:
        test_doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        if test_doc.needs_pass:
            return jsonify({'error': 'This PDF is password-protected. Please unlock it first using Unlock PDF.'}), 400
    except Exception:
        return jsonify({'error': 'Invalid or corrupted PDF file.'}), 400
    finally:
        if test_doc is not None:
            test_doc.close()

    try:
        target_bytes = target_kb * 1024
        compressed_bytes, target_met, method, note = compress_pdf_to_target(
            pdf_bytes,
            target_bytes,
            allow_aggressive=allow_aggressive,
        )
        safe_name = safe_upload_name(file.filename, 'document.pdf')
        stem = os.path.splitext(safe_name)[0]

        response = send_file(
            BytesIO(compressed_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{stem}_compressed_{target_kb}kb.pdf",
        )
        response.headers['X-Original-Size'] = str(len(pdf_bytes))
        response.headers['X-Compressed-Size'] = str(len(compressed_bytes))
        response.headers['X-Target-KB'] = str(target_kb)
        response.headers['X-Target-Met'] = 'true' if target_met else 'false'
        response.headers['X-Compress-Method'] = method
        response.headers['X-Compress-Note'] = note
        return response
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except Exception as exc:
        logger.exception("Compress PDF failed: %s", exc)
        return jsonify({'error': 'Failed to compress PDF. Please try another file.'}), 500


# ==========================================
# ID CARD TO A4 PDF & E-SIGN PDF ENDPOINTS
# ==========================================
def _load_card_image(file_storage, rotate_deg=0, grayscale=False):
    """Load an uploaded image or 1st page of a PDF into a clean RGB PIL Image."""
    raw = file_storage.read()
    if not raw:
        raise ValueError('Uploaded file is empty.')

    if has_extension(file_storage.filename, {'.pdf'}):
        src = fitz.open(stream=raw, filetype='pdf')
        try:
            if src.needs_pass:
                raise ValueError('Password-protected ID PDF must be unlocked first.')
            if len(src) == 0:
                raise ValueError('Uploaded PDF has no pages.')
            pix = src[0].get_pixmap(matrix=fitz.Matrix(3, 3), alpha=False)
            img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            pix = None
        finally:
            src.close()
    elif has_extension(file_storage.filename, ALLOWED_IMAGE_EXTS | {'.webp'}):
        with Image.open(BytesIO(raw)) as opened:
            opened = ImageOps.exif_transpose(opened)
            if opened.mode in ('RGBA', 'LA') or (opened.mode == 'P' and 'transparency' in opened.info):
                bg = Image.new('RGB', opened.size, (255, 255, 255))
                rgba = opened.convert('RGBA')
                bg.paste(rgba, mask=rgba.split()[3])
                img = bg
            else:
                img = opened.convert('RGB')
    else:
        raise ValueError('Only JPG, PNG, TIFF, WEBP images or PDF files are supported.')

    if rotate_deg in (90, 180, 270):
        img = img.rotate(-rotate_deg, expand=True)

    if grayscale:
        img = img.convert('L').convert('RGB')

    return img


def _fit_rect_preserve_aspect(container_rect, img_w, img_h, pad=4.0):
    """Fit an image centered inside container_rect while strictly preserving aspect ratio."""
    cw = max(1.0, container_rect.width - 2 * pad)
    ch = max(1.0, container_rect.height - 2 * pad)
    scale = min(cw / float(img_w), ch / float(img_h))
    rw = img_w * scale
    rh = img_h * scale
    x0 = container_rect.x0 + (container_rect.width - rw) / 2.0
    y0 = container_rect.y0 + (container_rect.height - rh) / 2.0
    return fitz.Rect(x0, y0, x0 + rw, y0 + rh)


@app.route('/api/id-card-to-pdf', methods=['POST'])
def api_id_card_to_pdf():
    front_file = request.files.get('front_file')
    back_file = request.files.get('back_file')

    if not front_file or not front_file.filename:
        return jsonify({'error': 'Please upload the front side of your ID card.'}), 400

    layout = request.form.get('layout', 'vertical')
    if layout not in ('vertical', 'horizontal'):
        layout = 'vertical'

    card_size = request.form.get('card_size', 'large')
    if card_size not in ('standard', 'large', 'fit'):
        card_size = 'large'

    add_border = str(request.form.get('add_border', 'true')).lower() in ('true', '1', 'on', 'yes')
    add_labels = str(request.form.get('add_labels', 'true')).lower() in ('true', '1', 'on', 'yes')
    grayscale = str(request.form.get('grayscale', 'false')).lower() in ('true', '1', 'on', 'yes')
    title = (request.form.get('title') or '').strip()[:80]

    try:
        front_rot = int(request.form.get('front_rotate', 0)) % 360
        back_rot = int(request.form.get('back_rotate', 0)) % 360
    except (TypeError, ValueError):
        front_rot, back_rot = 0, 0

    has_back = bool(back_file and back_file.filename)
    front_img = None
    back_img = None
    doc = None
    try:
        front_img = _load_card_image(front_file, rotate_deg=front_rot, grayscale=grayscale)
        if has_back:
            back_img = _load_card_image(back_file, rotate_deg=back_rot, grayscale=grayscale)

        # A4 portrait in points (1 mm = 2.83465 pt)
        mm = 2.83465
        page_w, page_h = 595.28, 841.89
        doc = fitz.open()
        page = doc.new_page(width=page_w, height=page_h)

        top_y = 48.0
        if title:
            title_w = fitz.get_text_length(title, fontname='hebo', fontsize=15)
            page.insert_text(
                fitz.Point((page_w - title_w) / 2.0, 56),
                title,
                fontname='hebo',
                fontsize=15,
                color=(0.12, 0.16, 0.23),
            )
            top_y = 90.0

        # Card slot dimensions (CR80 aspect ratio ~85.6 x 54 mm)
        if layout == 'horizontal' and has_back:
            if card_size == 'standard':
                slot_w, slot_h = 85.6 * mm, 54.0 * mm
            else:
                slot_w = (page_w - 72.0 - 20.0) / 2.0
                slot_h = slot_w * (54.0 / 85.6)
                if card_size == 'fit':
                    slot_h = min(slot_h * 1.15, 240.0)
            gap = 20.0
            total_w = slot_w * 2 + gap
            start_x = (page_w - total_w) / 2.0
            start_y = max(top_y + 20.0, (page_h - slot_h) / 2.0)
            slots = [
                (fitz.Rect(start_x, start_y, start_x + slot_w, start_y + slot_h), front_img, 'Front Side'),
                (fitz.Rect(start_x + slot_w + gap, start_y, start_x + slot_w * 2 + gap, start_y + slot_h), back_img, 'Back Side'),
            ]
        else:
            if card_size == 'standard':
                slot_w, slot_h = 85.6 * mm, 54.0 * mm
            elif card_size == 'large':
                slot_w, slot_h = 128.0 * mm, 80.7 * mm
            else:
                slot_w = page_w - 96.0
                slot_h = min(310.0, (page_h - top_y - 120.0) / (2.0 if has_back else 1.0))

            gap = 46.0 if add_labels else 28.0
            if has_back:
                total_h = slot_h * 2 + gap
                start_y = max(top_y + 22.0, (page_h - total_h) / 2.0)
                x0 = (page_w - slot_w) / 2.0
                slots = [
                    (fitz.Rect(x0, start_y, x0 + slot_w, start_y + slot_h), front_img, 'Front Side'),
                    (fitz.Rect(x0, start_y + slot_h + gap, x0 + slot_w, start_y + slot_h * 2 + gap), back_img, 'Back Side'),
                ]
            else:
                x0 = (page_w - slot_w) / 2.0
                start_y = max(top_y + 22.0, (page_h - slot_h) / 2.0)
                slots = [(fitz.Rect(x0, start_y, x0 + slot_w, start_y + slot_h), front_img, 'Front Side')]

        for rect, img, label in slots:
            if add_labels:
                lw = fitz.get_text_length(label, fontname='hebo', fontsize=9.5)
                page.insert_text(
                    fitz.Point(rect.x0 + (rect.width - lw) / 2.0, rect.y0 - 8),
                    label,
                    fontname='hebo',
                    fontsize=9.5,
                    color=(0.39, 0.45, 0.55),
                )

            if add_border:
                page.draw_rect(
                    rect,
                    color=(0.58, 0.64, 0.72),
                    width=0.9,
                    dashes='[4 3] 0',
                )

            img_buf = BytesIO()
            img.save(img_buf, format='JPEG', quality=92, optimize=True)
            fit_rect = _fit_rect_preserve_aspect(rect, img.width, img.height, pad=6.0)
            page.insert_image(fit_rect, stream=img_buf.getvalue())

        out_buf = BytesIO()
        doc.save(out_buf, garbage=4, deflate=True)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='id_card_a4.pdf',
        )
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except Exception as exc:
        logger.exception("ID Card to PDF failed: %s", exc)
        return jsonify({'error': 'Failed to generate ID card PDF.'}), 500
    finally:
        if front_img is not None:
            front_img.close()
        if back_img is not None:
            back_img.close()
        if doc is not None:
            doc.close()


@app.route('/api/sign-pdf', methods=['POST'])
def api_sign_pdf():
    file = request.files.get('pdf_file')
    placements_raw = request.form.get('placements', '[]')
    if not file or not file.filename:
        return jsonify({'error': 'Please upload a PDF file.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    try:
        placements = json.loads(placements_raw)
        if not isinstance(placements, list) or len(placements) == 0:
            return jsonify({'error': 'Please place at least one signature on the PDF.'}), 400
        if len(placements) > 100:
            return jsonify({'error': 'Too many signature placements (max 100).'}), 400
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid signature placement data.'}), 400

    doc = None
    try:
        pdf_bytes = file.read()
        doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        if doc.needs_pass:
            return jsonify({'error': 'This PDF is password-protected. Please unlock it first using Unlock PDF.'}), 400
        if len(doc) == 0:
            return jsonify({'error': 'PDF has no pages.'}), 400

        applied = 0
        for item in placements:
            if not isinstance(item, dict):
                continue
            try:
                page_idx = int(item.get('page', 0))
                x_ratio = float(item.get('x_ratio', 0.0))
                y_ratio = float(item.get('y_ratio', 0.0))
                w_ratio = float(item.get('w_ratio', 0.25))
                h_ratio = float(item.get('h_ratio', 0.1))
            except (TypeError, ValueError):
                continue

            if not (0 <= page_idx < len(doc)):
                continue
            if w_ratio <= 0 or h_ratio <= 0:
                continue

            data_url = str(item.get('image_data', ''))
            if not data_url.startswith('data:image/png;base64,'):
                continue
            b64_part = data_url.split(',', 1)[1]
            try:
                sig_bytes = base64.b64decode(b64_part, validate=True)
                with Image.open(BytesIO(sig_bytes)) as verify_img:
                    verify_img.verify()
            except Exception:
                continue

            page = doc[page_idx]
            pw, ph = float(page.rect.width), float(page.rect.height)
            x0 = max(0.0, min(pw - 5.0, x_ratio * pw))
            y0 = max(0.0, min(ph - 5.0, y_ratio * ph))
            rw = max(10.0, min(pw - x0, w_ratio * pw))
            rh = max(10.0, min(ph - y0, h_ratio * ph))

            sig_rect = fitz.Rect(x0, y0, x0 + rw, y0 + rh)
            page.insert_image(sig_rect, stream=sig_bytes, keep_proportion=True, overlay=True)
            applied += 1

        if applied == 0:
            return jsonify({'error': 'No valid signature placements could be applied.'}), 400

        out_buf = BytesIO()
        doc.save(out_buf, garbage=4, deflate=True)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Signed_{safe_upload_name(file.filename)}",
        )
    except Exception as exc:
        logger.exception("Sign PDF failed: %s", exc)
        return jsonify({'error': 'Failed to sign PDF.'}), 500
    finally:
        if doc is not None:
            doc.close()


@app.route('/merge', methods=['POST'])
def merge_pdfs():
    try:
        indices = []
        for key in request.files.keys():
            if key.startswith('pdf_'):
                try:
                    indices.append(int(key.split('_', 1)[1]))
                except ValueError:
                    pass

        indices.sort()
        if len(indices) < 2:
            return jsonify({'error': 'At least two PDF files are required.'}), 400

        writer = PdfWriter()
        for idx in indices:
            file = request.files[f'pdf_{idx}']
            if not file.filename:
                return jsonify({'error': 'All blocks must have a PDF file selected.'}), 400
            if not has_extension(file.filename, {'.pdf'}):
                return jsonify({'error': f'File {safe_upload_name(file.filename)} is not a valid PDF.'}), 400

            reader = PdfReader(file)
            total_pages = len(reader.pages)
            range_str = request.form.get(f'range_{idx}', '')

            try:
                pages = parse_page_range(range_str, total_pages)
            except ValueError as exc:
                return jsonify({'error': f'Error in document {idx + 1}: {exc}'}), 400

            for p in pages:
                writer.add_page(reader.pages[p])

        if len(writer.pages) == 0:
            return jsonify({'error': 'Selected ranges produced an empty PDF.'}), 400

        output_pdf = BytesIO()
        writer.write(output_pdf)
        output_pdf.seek(0)
        return send_file(
            output_pdf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='merged_output.pdf',
        )
    except Exception as exc:
        logger.exception("Merge failed: %s", exc)
        return jsonify({'error': 'Failed to merge PDFs. Ensure all files are valid, unencrypted PDFs.'}), 400


@app.route('/api/protect', methods=['POST'])
def api_protect():
    file = request.files.get('pdf_file')
    password = request.form.get('password', '')
    if not file or not file.filename or not password:
        return jsonify({'error': 'PDF file and password are required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        doc = fitz.open(stream=file.read(), filetype='pdf')
        out_buf = BytesIO()
        doc.save(out_buf, encryption=fitz.PDF_ENCRYPT_AES_256, user_pw=password, owner_pw=password)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Protected_{safe_upload_name(file.filename)}",
        )
    except Exception as exc:
        logger.exception("Protect failed: %s", exc)
        return jsonify({'error': 'Failed to protect PDF.'}), 400
    finally:
        if doc is not None:
            doc.close()


@app.route('/api/unprotect', methods=['POST'])
def api_unprotect():
    file = request.files.get('pdf_file')
    password = request.form.get('password', '')
    if not file or not file.filename:
        return jsonify({'error': 'PDF file is required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        doc = fitz.open(stream=file.read(), filetype='pdf')
        if doc.needs_pass:
            if not doc.authenticate(password):
                return jsonify({'error': 'Incorrect password.'}), 403

        out_buf = BytesIO()
        doc.save(out_buf, encryption=fitz.PDF_ENCRYPT_NONE)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Unlocked_{safe_upload_name(file.filename)}",
        )
    except Exception as exc:
        logger.exception("Unprotect failed: %s", exc)
        return jsonify({'error': 'Failed to unlock PDF.'}), 400
    finally:
        if doc is not None:
            doc.close()


@app.route('/api/watermark', methods=['POST'])
def api_watermark():
    file = request.files.get('pdf_file')
    if not file or not file.filename:
        return jsonify({'error': 'PDF file is required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        text = (request.form.get('text') or 'Watermark').strip()[:200] or 'Watermark'
        position = request.form.get('position', 'center')
        if position not in ('top', 'center', 'bottom'):
            position = 'center'

        try:
            opacity = max(0.05, min(1.0, float(request.form.get('opacity', 0.5))))
            size = max(6, min(200, int(request.form.get('size', 48))))
        except (TypeError, ValueError):
            return jsonify({'error': 'Opacity and font size must be valid numbers.'}), 400

        doc = fitz.open(stream=file.read(), filetype='pdf')
        for page in doc:
            rect = page.rect
            if position == 'top':
                y = rect.height * 0.15
            elif position == 'bottom':
                y = rect.height * 0.85
            else:
                y = rect.height / 2.0

            text_length = fitz.get_text_length(text, fontsize=size)
            x_pos = (rect.width - text_length) / 2.0
            page.insert_text(
                fitz.Point(x_pos, y),
                text,
                fontsize=size,
                fill_opacity=opacity,
                color=(0.5, 0.5, 0.5),
            )

        out_buf = BytesIO()
        doc.save(out_buf)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Watermarked_{safe_upload_name(file.filename)}",
        )
    except Exception as exc:
        logger.exception("Watermark failed: %s", exc)
        return jsonify({'error': 'Failed to apply watermark.'}), 400
    finally:
        if doc is not None:
            doc.close()


@app.route('/api/remove-pages', methods=['POST'])
def api_remove_pages():
    file = request.files.get('pdf_file')
    pages_str = request.form.get('pages', '').strip()
    if not file or not file.filename or not pages_str:
        return jsonify({'error': 'PDF file and pages to remove are required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        doc = fitz.open(stream=file.read(), filetype='pdf')
        total = len(doc)
        to_remove = set(parse_page_range(pages_str, total))
        if not to_remove:
            return jsonify({'error': 'No valid pages matched the provided range.'}), 400

        to_keep = [i for i in range(total) if i not in to_remove]
        if not to_keep:
            return jsonify({'error': 'Cannot remove all pages.'}), 400

        doc.select(to_keep)
        out_buf = BytesIO()
        doc.save(out_buf)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Reduced_{safe_upload_name(file.filename)}",
        )
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except Exception as exc:
        logger.exception("Remove pages failed: %s", exc)
        return jsonify({'error': 'Failed to remove pages.'}), 400
    finally:
        if doc is not None:
            doc.close()


@app.route('/api/add-pages', methods=['POST'])
def api_add_pages():
    main_file = request.files.get('main_pdf')
    addon_file = request.files.get('addon_file')
    if not main_file or not main_file.filename or not addon_file or not addon_file.filename:
        return jsonify({'error': 'Main PDF and Addon file are required.'}), 400
    if not has_extension(main_file.filename, {'.pdf'}):
        return jsonify({'error': 'Main file must be a PDF.'}), 400

    addon_is_pdf = has_extension(addon_file.filename, {'.pdf'})
    addon_is_img = has_extension(addon_file.filename, ALLOWED_IMAGE_EXTS)
    if not addon_is_pdf and not addon_is_img:
        return jsonify({'error': 'Addon file must be a PDF or image (PNG, JPG, TIFF).'}), 400

    main_doc = None
    addon_doc = None
    converted_doc = None
    try:
        position = request.form.get('position', 'end')
        try:
            custom_page = max(0, int(request.form.get('custom_page', 1)) - 1)
        except (TypeError, ValueError):
            return jsonify({'error': 'Custom page number must be a valid integer.'}), 400

        main_doc = fitz.open(stream=main_file.read(), filetype='pdf')
        addon_data = addon_file.read()

        if addon_is_pdf:
            addon_doc = fitz.open(stream=addon_data, filetype='pdf')
            source_doc = addon_doc
        else:
            ext = os.path.splitext(addon_file.filename)[1].lstrip('.').lower()
            addon_doc = fitz.open(stream=addon_data, filetype=ext)
            pdfbytes = addon_doc.convert_to_pdf()
            converted_doc = fitz.open('pdf', pdfbytes)
            source_doc = converted_doc

        insert_idx = len(main_doc)
        if position == 'start':
            insert_idx = 0
        elif position == 'custom':
            insert_idx = max(0, min(custom_page, len(main_doc)))

        main_doc.insert_pdf(source_doc, start_at=insert_idx)
        out_buf = BytesIO()
        main_doc.save(out_buf)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Expanded_{safe_upload_name(main_file.filename)}",
        )
    except Exception as exc:
        logger.exception("Add pages failed: %s", exc)
        return jsonify({'error': 'Failed to add pages to PDF.'}), 400
    finally:
        for d in (converted_doc, addon_doc, main_doc):
            if d is not None:
                d.close()


@app.route('/api/rearrange', methods=['POST'])
def api_rearrange():
    file = request.files.get('pdf_file')
    order_str = request.form.get('order', '').strip()
    if not file or not file.filename or not order_str:
        return jsonify({'error': 'PDF file and page ordering are required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        doc = fitz.open(stream=file.read(), filetype='pdf')
        try:
            order = [int(x.strip()) for x in order_str.split(',') if x.strip() != '']
        except ValueError:
            return jsonify({'error': 'Order must be comma-separated page indices.'}), 400

        valid_order = [p for p in order if 0 <= p < len(doc)]
        if not valid_order:
            return jsonify({'error': 'No valid page indices provided.'}), 400

        doc.select(valid_order)
        out_buf = BytesIO()
        doc.save(out_buf)
        out_buf.seek(0)
        return send_file(
            out_buf,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"Rearranged_{safe_upload_name(file.filename)}",
        )
    except Exception as exc:
        logger.exception("Rearrange failed: %s", exc)
        return jsonify({'error': 'Failed to rearrange PDF.'}), 400
    finally:
        if doc is not None:
            doc.close()


@app.route('/api/add_page_numbers', methods=['POST'])
def add_page_numbers():
    file = request.files.get('pdf_file')
    if not file or not file.filename:
        return jsonify({'error': 'PDF file is required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    doc = None
    try:
        range_str = request.form.get('range', '').strip()
        prefix = (request.form.get('prefix') or '')[:30]
        try:
            start_num = int(request.form.get('start_num', 1))
        except (TypeError, ValueError):
            start_num = 1
        position = request.form.get('position', 'bottom-center')
        try:
            size = max(6, min(72, int(request.form.get('size', 12))))
        except (TypeError, ValueError):
            size = 12
        color_hex = (request.form.get('color') or '#000000').lstrip('#')
        if not HEX_COLOR_RE.match(color_hex):
            color_hex = '000000'
        color_tuple = (
            int(color_hex[0:2], 16) / 255.0,
            int(color_hex[2:4], 16) / 255.0,
            int(color_hex[4:6], 16) / 255.0,
        )

        doc = fitz.open(stream=file.read(), filetype='pdf')
        total_pages = len(doc)
        pages = parse_page_range(range_str, total_pages) if range_str else list(range(total_pages))
        if not pages:
            return jsonify({'error': 'No valid pages matched the provided range.'}), 400

        for p in pages:
            page = doc[p]
            rect = page.rect
            text_str = f"{prefix}{start_num}"
            start_num += 1

            apx_width = fitz.get_text_length(text_str, fontname='helv', fontsize=size)
            x = rect.width / 2.0 - apx_width / 2.0
            y = rect.height - 30

            if position == 'bottom-right':
                x = rect.width - 30 - apx_width
            elif position == 'top-right':
                x = rect.width - 30 - apx_width
                y = 30 + size

            page.insert_text(fitz.Point(x, y), text_str, fontname='helv', fontsize=size, color=color_tuple)

        out_pdf = BytesIO()
        doc.save(out_pdf, garbage=4, deflate=True)
        out_pdf.seek(0)
        return send_file(
            out_pdf,
            as_attachment=True,
            download_name='numbered_document.pdf',
            mimetype='application/pdf',
        )
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except Exception as exc:
        logger.exception("Add page numbers failed: %s", exc)
        return jsonify({'error': 'Failed to add page numbers.'}), 400
    finally:
        if doc is not None:
            doc.close()


# ==========================================
# CONVERSION ENDPOINTS
# ==========================================
@app.route('/api/convert/pdf-to-word', methods=['POST'])
def api_pdf_to_word():
    files = request.files.getlist('files')
    outputs = []
    errors = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for f in files:
            if not f.filename:
                continue
            safe_name = safe_upload_name(f.filename, 'document.pdf')
            if not has_extension(safe_name, {'.pdf'}):
                errors.append(f"{safe_name}: not a PDF file")
                continue

            pdf_path = unique_temp_path(tmpdir, safe_name, forced_ext='.pdf')
            docx_name = os.path.splitext(safe_name)[0] + '.docx'
            docx_path = unique_temp_path(tmpdir, docx_name, forced_ext='.docx')
            f.save(pdf_path)

            cv = None
            try:
                cv = PDF2Docx(pdf_path)
                cv.convert(docx_path)
                with open(docx_path, 'rb') as df:
                    outputs.append((docx_name, df.read()))
            except Exception as exc:
                logger.exception("PDF to Word failed for %s: %s", safe_name, exc)
                errors.append(f"{safe_name}: conversion failed")
            finally:
                if cv is not None:
                    try:
                        cv.close()
                    except Exception:
                        pass

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No PDF files provided.'}), 400
    return serve_converted_files(outputs, 'word_docs.zip')


@app.route('/api/convert/word-to-pdf', methods=['POST'])
def api_word_to_pdf():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    co_init = False
    if platform.system() == 'Windows':
        try:
            import pythoncom
            pythoncom.CoInitialize()
            co_init = True
        except Exception as exc:
            logger.warning("Failed to initialize COM: %s", exc)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            for f in files:
                if not f.filename:
                    continue
                safe_name = safe_upload_name(f.filename, 'document.docx')
                if not has_extension(safe_name, ALLOWED_WORD_EXTS):
                    errors.append(f"{safe_name}: unsupported Word format")
                    continue

                ext = os.path.splitext(safe_name)[1].lower()
                in_path = unique_temp_path(tmpdir, safe_name, forced_ext=ext)
                pdf_name = os.path.splitext(safe_name)[0] + '.pdf'
                f.save(in_path)

                try:
                    if platform.system() == 'Windows':
                        from docx2pdf import convert as docx2pdf_convert
                        out_path = os.path.join(tmpdir, os.path.splitext(os.path.basename(in_path))[0] + '.pdf')
                        docx2pdf_convert(os.path.abspath(in_path), os.path.abspath(out_path))
                    else:
                        out_path = convert_with_libreoffice(in_path, tmpdir)

                    with open(out_path, 'rb') as pf:
                        outputs.append((pdf_name, pf.read()))
                except subprocess.TimeoutExpired:
                    logger.error("Word to PDF timed out for %s", safe_name)
                    errors.append(f"{safe_name}: conversion timed out")
                except Exception as exc:
                    logger.exception("Word to PDF failed for %s: %s", safe_name, exc)
                    errors.append(f"{safe_name}: conversion failed")
    finally:
        if co_init:
            try:
                import pythoncom
                pythoncom.CoUninitialize()
            except Exception:
                pass

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No Word files provided.'}), 400
    return serve_converted_files(outputs, 'converted_pdfs.zip')


@app.route('/api/convert/pdf-to-excel', methods=['POST'])
def api_pdf_to_excel():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    for f in files:
        if not f.filename:
            continue
        safe_name = safe_upload_name(f.filename, 'document.pdf')
        if not has_extension(safe_name, {'.pdf'}):
            errors.append(f"{safe_name}: not a PDF file")
            continue

        doc = None
        try:
            excel_name = os.path.splitext(safe_name)[0] + '.xlsx'
            out_io = BytesIO()
            doc = fitz.open(stream=f.read(), filetype='pdf')
            if len(doc) > MAX_PDF_PAGES:
                errors.append(f"{safe_name}: exceeds max {MAX_PDF_PAGES} pages")
                continue

            with pd.ExcelWriter(out_io, engine='openpyxl') as writer:
                has_sheets = False
                for i, page in enumerate(doc):
                    tabs = page.find_tables()
                    if tabs and tabs.tables:
                        for t_idx, table in enumerate(tabs.tables):
                            df = table.to_pandas()
                            sheet_name = f"P{i + 1}_T{t_idx + 1}"[:31]
                            df.to_excel(writer, sheet_name=sheet_name, index=False)
                            has_sheets = True

                if not has_sheets:
                    df_empty = pd.DataFrame([['No tables found in this document']], columns=['Info'])
                    df_empty.to_excel(writer, sheet_name='Info', index=False)

            outputs.append((excel_name, out_io.getvalue()))
        except Exception as exc:
            logger.exception("PDF to Excel failed for %s: %s", safe_name, exc)
            errors.append(f"{safe_name}: conversion failed")
        finally:
            if doc is not None:
                doc.close()

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No PDF files provided.'}), 400
    return serve_converted_files(outputs, 'excel_sheets.zip')


@app.route('/api/convert/excel-to-pdf', methods=['POST'])
def api_excel_to_pdf():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    for f in files:
        if not f.filename:
            continue
        safe_name = safe_upload_name(f.filename, 'sheet.xlsx')
        if not has_extension(safe_name, ALLOWED_EXCEL_EXTS):
            errors.append(f"{safe_name}: unsupported spreadsheet format")
            continue

        doc = None
        try:
            pdf_name = os.path.splitext(safe_name)[0] + '.pdf'
            if has_extension(safe_name, {'.csv'}):
                df = pd.read_csv(f, nrows=MAX_EXCEL_ROWS)
            else:
                df = pd.read_excel(f, nrows=MAX_EXCEL_ROWS)

            df = df.dropna(how='all', axis=0).dropna(how='all', axis=1)
            text = df.to_string() if not df.empty else 'Empty spreadsheet'

            doc = fitz.open()
            page_w, page_h = 842, 595
            margin = 36
            font_size = 7.5
            line_height = font_size * 1.35
            lines_per_page = max(1, int((page_h - 2 * margin) / line_height))
            max_chars_per_line = 165

            wrapped_lines = []
            for raw_line in text.splitlines():
                if len(raw_line) <= max_chars_per_line:
                    wrapped_lines.append(raw_line)
                else:
                    for start in range(0, len(raw_line), max_chars_per_line):
                        wrapped_lines.append(raw_line[start:start + max_chars_per_line])

            for i in range(0, len(wrapped_lines), lines_per_page):
                page = doc.new_page(width=page_w, height=page_h)
                chunk = '\n'.join(wrapped_lines[i:i + lines_per_page])
                page.insert_text(fitz.Point(margin, margin + font_size), chunk, fontname='cour', fontsize=font_size)

            out_io = BytesIO()
            doc.save(out_io, garbage=4, deflate=True)
            outputs.append((pdf_name, out_io.getvalue()))
        except Exception as exc:
            logger.exception("Excel to PDF failed for %s: %s", safe_name, exc)
            errors.append(f"{safe_name}: conversion failed")
        finally:
            if doc is not None:
                doc.close()

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No Excel files provided.'}), 400
    return serve_converted_files(outputs, 'converted_pdfs.zip')


@app.route('/api/convert/pdf-to-ppt', methods=['POST'])
def api_pdf_to_ppt():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    for f in files:
        if not f.filename:
            continue
        safe_name = safe_upload_name(f.filename, 'document.pdf')
        if not has_extension(safe_name, {'.pdf'}):
            errors.append(f"{safe_name}: not a PDF file")
            continue

        doc = None
        try:
            ppt_name = os.path.splitext(safe_name)[0] + '.pptx'
            prs = Presentation()
            blank_layout = prs.slide_layouts[6]
            doc = fitz.open(stream=f.read(), filetype='pdf')
            if len(doc) > MAX_PDF_PAGES:
                errors.append(f"{safe_name}: exceeds max {MAX_PDF_PAGES} pages")
                continue

            for page in doc:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img_stream = BytesIO(pix.tobytes('png'))
                slide = prs.slides.add_slide(blank_layout)
                slide.shapes.add_picture(img_stream, 0, 0, width=Inches(10))

            out_ppt = BytesIO()
            prs.save(out_ppt)
            outputs.append((ppt_name, out_ppt.getvalue()))
        except Exception as exc:
            logger.exception("PDF to PPT failed for %s: %s", safe_name, exc)
            errors.append(f"{safe_name}: conversion failed")
        finally:
            if doc is not None:
                doc.close()

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No PDF files provided.'}), 400
    return serve_converted_files(outputs, 'presentations.zip')


@app.route('/api/convert/ppt-to-pdf', methods=['POST'])
def api_ppt_to_pdf():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    co_init = False
    if platform.system() == 'Windows':
        try:
            import pythoncom
            pythoncom.CoInitialize()
            co_init = True
        except Exception as exc:
            logger.warning("Failed to initialize COM: %s", exc)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            for f in files:
                if not f.filename:
                    continue
                safe_name = safe_upload_name(f.filename, 'presentation.pptx')
                if not has_extension(safe_name, ALLOWED_PPT_EXTS):
                    errors.append(f"{safe_name}: unsupported presentation format")
                    continue

                ext = os.path.splitext(safe_name)[1].lower()
                in_path = unique_temp_path(tmpdir, safe_name, forced_ext=ext)
                pdf_name = os.path.splitext(safe_name)[0] + '.pdf'
                f.save(in_path)

                try:
                    if platform.system() == 'Windows':
                        import win32com.client
                        out_path = os.path.join(tmpdir, os.path.splitext(os.path.basename(in_path))[0] + '.pdf')
                        powerpoint = None
                        try:
                            powerpoint = win32com.client.Dispatch('Powerpoint.Application')
                            deck = powerpoint.Presentations.Open(os.path.abspath(in_path), WithWindow=False)
                            deck.SaveAs(os.path.abspath(out_path), 32)  # 32 = ppSaveAsPDF
                            deck.Close()
                        finally:
                            if powerpoint:
                                try:
                                    powerpoint.Quit()
                                except Exception:
                                    pass
                    else:
                        out_path = convert_with_libreoffice(in_path, tmpdir)

                    with open(out_path, 'rb') as pf:
                        outputs.append((pdf_name, pf.read()))
                except subprocess.TimeoutExpired:
                    logger.error("PPT to PDF timed out for %s", safe_name)
                    errors.append(f"{safe_name}: conversion timed out")
                except Exception as exc:
                    logger.exception("PPT to PDF failed for %s: %s", safe_name, exc)
                    errors.append(f"{safe_name}: conversion failed")
    finally:
        if co_init:
            try:
                import pythoncom
                pythoncom.CoUninitialize()
            except Exception:
                pass

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No presentation files provided.'}), 400
    return serve_converted_files(outputs, 'converted_pdfs.zip')


@app.route('/api/convert/jpg-to-pdf', methods=['POST'])
def api_jpg_to_pdf():
    files = request.files.getlist('files')
    images = []
    try:
        for f in files:
            if not f.filename or not has_extension(f.filename, ALLOWED_IMAGE_EXTS):
                continue
            try:
                with Image.open(f) as raw_img:
                    images.append(raw_img.convert('RGB'))
            except Exception as exc:
                logger.warning("Skipping invalid image %s: %s", f.filename, exc)

        if not images:
            return jsonify({'error': 'No valid images found (supported: PNG, JPG, JPEG, TIFF).'}), 400

        out_pdf = BytesIO()
        images[0].save(out_pdf, format='PDF', save_all=True, append_images=images[1:])
        out_pdf.seek(0)
        return send_file(out_pdf, mimetype='application/pdf', as_attachment=True, download_name='converted_images.pdf')
    finally:
        for img in images:
            try:
                img.close()
            except Exception:
                pass


@app.route('/api/convert/pdf-to-jpg', methods=['POST'])
def api_pdf_to_jpg():
    files = request.files.getlist('files')
    outputs = []
    errors = []

    for f in files:
        if not f.filename:
            continue
        safe_name = safe_upload_name(f.filename, 'document.pdf')
        if not has_extension(safe_name, {'.pdf'}):
            errors.append(f"{safe_name}: not a PDF file")
            continue

        doc = None
        try:
            base_name = os.path.splitext(safe_name)[0]
            doc = fitz.open(stream=f.read(), filetype='pdf')
            if len(doc) > MAX_PDF_PAGES:
                errors.append(f"{safe_name}: exceeds max {MAX_PDF_PAGES} pages")
                continue

            for i, page in enumerate(doc):
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                outputs.append((f"{base_name}_page_{i + 1}.jpg", pix.tobytes('jpeg')))
        except Exception as exc:
            logger.exception("PDF to JPG failed for %s: %s", safe_name, exc)
            errors.append(f"{safe_name}: conversion failed")
        finally:
            if doc is not None:
                doc.close()

    if not outputs:
        return jsonify({'error': '; '.join(errors) if errors else 'No PDF files provided.'}), 400
    return serve_converted_files(outputs, 'extracted_images.zip')


# ==========================================
# PDF EDITOR ROUTES (BOUNDED & SANITIZED)
# ==========================================
@app.route('/api/upload_edit', methods=['POST'])
def upload_edit():
    file = request.files.get('edit_pdf')
    if not file or not file.filename:
        return jsonify({'error': 'PDF file is required.'}), 400
    if not has_extension(file.filename, {'.pdf'}):
        return jsonify({'error': 'Please upload a valid PDF file.'}), 400

    pdf_bytes = file.read()
    try:
        doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        total_pages = len(doc)
    except Exception:
        return jsonify({'error': 'Invalid PDF file.'}), 400

    cleanup_edit_sessions()
    session_id = str(uuid.uuid4())
    with EDIT_LOCK:
        EDIT_SESSIONS[session_id] = {
            'bytes': pdf_bytes,
            'filename': safe_upload_name(file.filename, 'document.pdf'),
            'doc': doc,
            'last_access': time.time(),
        }

    return jsonify({'session_id': session_id, 'total_pages': total_pages})


@app.route('/api/edit_session/<session_id>', methods=['DELETE', 'POST'])
def delete_edit_session(session_id):
    with EDIT_LOCK:
        entry = EDIT_SESSIONS.pop(session_id, None)
    if entry:
        _close_session_doc(entry)
    return jsonify({'success': True})


@app.route('/api/get_pdf/<session_id>')
def get_pdf(session_id):
    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired or invalid'}), 404
    return send_file(BytesIO(entry['bytes']), mimetype='application/pdf')


def _detect_font_meta(raw_font_name, flags):
    """Map an arbitrary PDF font name + flags to clean family group and bold/italic state."""
    name = (raw_font_name or '').lower()
    is_bold = bool(flags & 16) or any(k in name for k in ('bold', 'black', 'heavy', 'semibold', 'demi', 'medi'))
    is_italic = bool(flags & 2) or any(k in name for k in ('italic', 'oblique', 'slanted'))

    if any(k in name for k in ('cour', 'mono', 'consolas', 'menlo', 'typewriter', 'fixed')):
        group = 'courier'
    elif any(k in name for k in ('times', 'serif', 'georgia', 'garamond', 'cambria', 'palatino', 'minion', 'bodoni', 'tiro')):
        group = 'times'
    else:
        group = 'helvetica'

    return group, is_bold, is_italic


def _pymupdf_base_font(font_group, is_bold, is_italic):
    """Return exact PyMuPDF Base-14 font code matching family + bold + italic."""
    table = {
        'helvetica': {
            (False, False): 'helv',
            (True, False): 'hebo',
            (False, True): 'heit',
            (True, True): 'hebi',
        },
        'times': {
            (False, False): 'tiro',
            (True, False): 'tibo',
            (False, True): 'tiit',
            (True, True): 'tibi',
        },
        'courier': {
            (False, False): 'cour',
            (True, False): 'cobo',
            (False, True): 'coit',
            (True, True): 'cobi',
        },
    }
    group = table.get((font_group or 'helvetica').lower(), table['helvetica'])
    return group[(bool(is_bold), bool(is_italic))]


def _int_color_to_hex(color_int):
    try:
        val = int(color_int) & 0xFFFFFF
        return f"#{val:06x}"
    except (TypeError, ValueError):
        return '#000000'


@app.route('/api/page_data/<session_id>/<int:page_num>')
def get_page_data(session_id, page_num):
    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired or invalid'}), 404

    with EDIT_LOCK:
        doc = entry['doc']
        if page_num < 0 or page_num >= len(doc):
            return jsonify({'error': 'Invalid page number'}), 400

        page = doc[page_num]
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        img_base64 = base64.b64encode(pix.tobytes('png')).decode('utf-8')
        dict_data = page.get_text('dict')
        orig_rect = page.rect
        pix = None

    text_blocks = []
    for bi, block in enumerate(dict_data.get('blocks', [])):
        if block.get('type') != 0:
            continue
        for li, line in enumerate(block.get('lines', [])):
            for si, span in enumerate(line.get('spans', [])):
                raw_text = span.get('text', '')
                if not raw_text or not raw_text.strip():
                    continue
                font_name = span.get('font', 'Helvetica')
                flags = int(span.get('flags', 0))
                font_group, is_bold, is_italic = _detect_font_meta(font_name, flags)
                origin = span.get('origin', [span['bbox'][0], span['bbox'][3]])
                text_blocks.append({
                    'id': f'p{page_num}_b{bi}_l{li}_s{si}',
                    'text': raw_text,
                    'bbox': [round(float(v), 2) for v in span['bbox']],
                    'origin': [round(float(origin[0]), 2), round(float(origin[1]), 2)],
                    'font': font_name,
                    'fontGroup': font_group,
                    'bold': is_bold,
                    'italic': is_italic,
                    'size': round(float(span.get('size', 12.0)), 2),
                    'color': _int_color_to_hex(span.get('color', 0)),
                    'flags': flags,
                })

    return jsonify({
        'image': f"data:image/png;base64,{img_base64}",
        'width': round(float(orig_rect.width), 2),
        'height': round(float(orig_rect.height), 2),
        'blocks': text_blocks,
    })


@app.route('/api/reorder_pages', methods=['POST'])
def reorder_pages():
    data = request.get_json(silent=True) or {}
    session_id = data.get('session_id')
    new_order = data.get('new_order', [])

    if not isinstance(new_order, list) or len(new_order) > MAX_PDF_PAGES:
        return jsonify({'error': 'Invalid page order list.'}), 400

    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired'}), 404

    with EDIT_LOCK:
        old_doc = entry['doc']
        new_doc = fitz.open()
        for item in new_order:
            if item == 'BLANK':
                w, h = 595, 842
                if len(old_doc) > 0:
                    rect = old_doc[0].rect
                    w, h = rect.width, rect.height
                new_doc.new_page(width=w, height=h)
            else:
                try:
                    idx = int(item)
                except (TypeError, ValueError):
                    continue
                if 0 <= idx < len(old_doc):
                    new_doc.insert_pdf(old_doc, from_page=idx, to_page=idx)

        out_pdf = BytesIO()
        new_doc.save(out_pdf, garbage=4, deflate=True)
        entry['doc'] = new_doc
        entry['bytes'] = out_pdf.getvalue()
        total_pages = len(new_doc)
        try:
            old_doc.close()
        except Exception:
            pass

    return jsonify({'success': True, 'total_pages': total_pages})


@app.route('/api/delete_page', methods=['POST'])
def delete_page():
    data = request.get_json(silent=True) or {}
    session_id = data.get('session_id')
    try:
        page_num = int(data.get('page_num'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid page number'}), 400

    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired'}), 404

    with EDIT_LOCK:
        doc = entry['doc']
        if page_num < 0 or page_num >= len(doc):
            return jsonify({'error': 'Invalid page number'}), 400
        doc.delete_page(page_num)
        out_pdf = BytesIO()
        doc.save(out_pdf, garbage=4, deflate=True)
        entry['bytes'] = out_pdf.getvalue()
        total_pages = len(doc)

    return jsonify({'success': True, 'total_pages': total_pages})


def _wrap_text_to_width(text, fontname, fontsize, max_width):
    """Wrap text (preserving explicit newlines) so no line exceeds max_width in PDF points."""
    if not max_width or max_width <= fontsize:
        return text.splitlines() or ['']

    wrapped = []
    for paragraph in text.splitlines():
        if not paragraph:
            wrapped.append('')
            continue
        words = paragraph.split(' ')
        current = ''
        for word in words:
            candidate = f"{current} {word}" if current else word
            if fitz.get_text_length(candidate, fontname=fontname, fontsize=fontsize) <= max_width:
                current = candidate
            else:
                if current:
                    wrapped.append(current)
                    current = ''
                # Handle a single very long word that itself exceeds max_width
                if fitz.get_text_length(word, fontname=fontname, fontsize=fontsize) <= max_width:
                    current = word
                else:
                    chunk = ''
                    for ch in word:
                        test_chunk = chunk + ch
                        if chunk and fitz.get_text_length(test_chunk, fontname=fontname, fontsize=fontsize) > max_width:
                            wrapped.append(chunk)
                            chunk = ch
                        else:
                            chunk = test_chunk
                    current = chunk
        wrapped.append(current)
    return wrapped


@app.route('/api/save_edit', methods=['POST'])
def save_edit():
    data = request.get_json(silent=True) or {}
    session_id = data.get('session_id')
    try:
        page_num = int(data.get('page_num'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid page number'}), 400

    edits = data.get('edits', [])
    deleted_blocks = data.get('deleted', [])
    if not isinstance(edits, list) or not isinstance(deleted_blocks, list):
        return jsonify({'error': 'Invalid edit payload'}), 400

    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired or invalid'}), 404

    with EDIT_LOCK:
        doc = entry['doc']
        if page_num < 0 or page_num >= len(doc):
            return jsonify({'error': 'Invalid page number'}), 400

        page = doc[page_num]

        # 1. Remove ONLY the targeted text glyphs while preserving ALL background colors,
        #    borders, lines, tables, and images (zero ugly white boxes!)
        has_redactions = False
        for del_bbox in deleted_blocks:
            if isinstance(del_bbox, (list, tuple)) and len(del_bbox) == 4:
                try:
                    x0, y0, x1, y1 = [float(v) for v in del_bbox]
                    rect = fitz.Rect(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5)
                    if not rect.is_empty and rect.is_valid:
                        page.add_redact_annot(rect, fill=False)
                        has_redactions = True
                except (TypeError, ValueError):
                    continue

        if has_redactions:
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE,
            )

        # 2. Insert replacement / new text with exact font group, weight, italic, size, color & baseline
        for edit in edits:
            if not isinstance(edit, dict):
                continue
            raw_text = str(edit.get('text', ''))
            if not raw_text:
                continue

            bbox = edit.get('new_bbox')
            if not (isinstance(bbox, (list, tuple)) and len(bbox) == 4):
                continue

            try:
                b_vals = [float(v) for v in bbox]
                fontsize = max(4.0, min(144.0, float(edit.get('fontSize', 12))))
            except (TypeError, ValueError):
                continue

            raw_font = str(edit.get('fontFamily') or edit.get('fontGroup') or edit.get('fontFamilly') or 'helvetica').lower()
            is_bold = bool(edit.get('bold', False))
            is_italic = bool(edit.get('italic', False))
            is_underline = bool(edit.get('underline', False))

            if 'times' in raw_font or 'serif' in raw_font or raw_font in ('tiro', 'tibo', 'tiit', 'tibi'):
                font_group = 'times'
            elif 'cour' in raw_font or 'mono' in raw_font or raw_font in ('cobo', 'coit', 'cobi'):
                font_group = 'courier'
            else:
                font_group = 'helvetica'

            pymupdf_font = _pymupdf_base_font(font_group, is_bold, is_italic)

            color_hex = str(edit.get('color', '#000000')).lstrip('#')
            if not HEX_COLOR_RE.match(color_hex):
                color_hex = '000000'
            color_tuple = (
                int(color_hex[0:2], 16) / 255.0,
                int(color_hex[2:4], 16) / 255.0,
                int(color_hex[4:6], 16) / 255.0,
            )

            # Use exact original baseline origin when available, otherwise compute from bbox
            origin = edit.get('origin')
            if isinstance(origin, (list, tuple)) and len(origin) == 2:
                try:
                    start_x = float(origin[0])
                    start_y = float(origin[1])
                except (TypeError, ValueError):
                    start_x = b_vals[0]
                    start_y = b_vals[1] + fontsize * 0.85
            else:
                start_x = b_vals[0]
                start_y = b_vals[1] + fontsize * 0.85

            line_height = fontsize * 1.2
            page_w = float(page.rect.width)
            right_margin = 24.0
            available_w = max(40.0, page_w - start_x - right_margin)
            raw_max_w = edit.get('maxWidth')
            if raw_max_w is not None:
                try:
                    max_w = max(40.0, min(available_w, float(raw_max_w)))
                except (TypeError, ValueError):
                    max_w = available_w
            else:
                max_w = available_w

            wrapped_lines = _wrap_text_to_width(raw_text, pymupdf_font, fontsize, max_w)
            try:
                for line_idx, line_str in enumerate(wrapped_lines):
                    y_pos = start_y + (line_idx * line_height)
                    pt = fitz.Point(start_x, y_pos)
                    page.insert_text(
                        pt,
                        line_str,
                        fontname=pymupdf_font,
                        fontsize=fontsize,
                        color=color_tuple,
                    )
                    if is_underline and line_str.strip():
                        text_w = fitz.get_text_length(line_str, fontname=pymupdf_font, fontsize=fontsize)
                        ul_y = y_pos + max(1.0, fontsize * 0.1)
                        page.draw_line(
                            fitz.Point(start_x, ul_y),
                            fitz.Point(start_x + text_w, ul_y),
                            color=color_tuple,
                            width=max(0.5, fontsize * 0.06),
                        )
            except Exception as exc:
                logger.warning("Error inserting edited text: %s", exc)

        # Keep raw bytes synchronized with modified doc
        out_pdf = BytesIO()
        doc.save(out_pdf, garbage=4, deflate=True)
        entry['bytes'] = out_pdf.getvalue()

    return jsonify({'success': True})


@app.route('/api/download_edit/<session_id>')
def download_edit(session_id):
    entry = get_edit_session(session_id)
    if not entry:
        return jsonify({'error': 'Session expired or not found'}), 404

    with EDIT_LOCK:
        doc = entry['doc']
        filename = entry['filename']
        out_pdf = BytesIO()
        doc.save(out_pdf, garbage=4, deflate=True)
        out_pdf.seek(0)

    return send_file(
        out_pdf,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"edited_{safe_upload_name(filename)}",
    )


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    port = int(os.environ.get('PORT', '5000'))
    app.run(debug=debug_mode, host='127.0.0.1', port=port)
