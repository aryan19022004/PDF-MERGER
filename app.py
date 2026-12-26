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
from PIL import Image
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
CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'docbind@gmail.com').strip() or 'docbind@gmail.com'
SOCIAL_LINKEDIN = os.environ.get('SOCIAL_LINKEDIN', '#').strip() or '#'
SOCIAL_TWITTER = os.environ.get('SOCIAL_TWITTER', '#').strip() or '#'
SOCIAL_INSTAGRAM = os.environ.get('SOCIAL_INSTAGRAM', '#').strip() or '#'
ADSENSE_CLIENT_ID = os.environ.get('ADSENSE_CLIENT_ID', '').strip()
ADSENSE_PUBLISHER_ID = os.environ.get('ADSENSE_PUBLISHER_ID', '').strip()

# Guard against decompression bombs in Pillow
Image.MAX_IMAGE_PIXELS = 40_000_000

# Resource safety limits
MAX_PDF_PAGES = int(os.environ.get('MAX_PDF_PAGES', '150'))
LIBREOFFICE_TIMEOUT = int(os.environ.get('LIBREOFFICE_TIMEOUT', '90'))
MAX_EDIT_SESSIONS = int(os.environ.get('MAX_EDIT_SESSIONS', '20'))
EDIT_SESSION_TTL_SECONDS = int(os.environ.get('EDIT_SESSION_TTL_SECONDS', '1800'))
MAX_EXCEL_ROWS = int(os.environ.get('MAX_EXCEL_ROWS', '5000'))

ALLOWED_IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.tiff', '.tif'}
ALLOWED_WORD_EXTS = {'.doc', '.docx', '.odt', '.rtf'}
ALLOWED_PPT_EXTS = {'.ppt', '.pptx', '.odp'}
ALLOWED_EXCEL_EXTS = {'.xls', '.xlsx', '.csv'}

HEX_COLOR_RE = re.compile(r'^[0-9a-fA-F]{6}$')
ADSENSE_CLIENT_RE = re.compile(r'^ca-pub-\d{10,20}$')
ADSENSE_PUB_RE = re.compile(r'^pub-\d{10,20}$')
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
        "Disallow: /edit\n"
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
# TOOL API ENDPOINTS
# ==========================================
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


@app.route('/api/edit_session/<session_id>', methods=['DELETE'])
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
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img_base64 = base64.b64encode(pix.tobytes('png')).decode('utf-8')
        dict_data = page.get_text('dict')
        orig_rect = page.rect

    text_blocks = []
    for block in dict_data.get('blocks', []):
        if block.get('type') == 0:
            for line in block.get('lines', []):
                for span in line.get('spans', []):
                    if span.get('text', '').strip():
                        text_blocks.append({
                            'id': str(uuid.uuid4()),
                            'text': span['text'],
                            'bbox': span['bbox'],
                            'font': span['font'],
                            'size': span['size'],
                            'color': span['color'],
                            'flags': span['flags'],
                        })

    return jsonify({
        'image': f"data:image/png;base64,{img_base64}",
        'width': orig_rect.width,
        'height': orig_rect.height,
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
        for del_bbox in deleted_blocks:
            if isinstance(del_bbox, (list, tuple)) and len(del_bbox) == 4:
                try:
                    rect = fitz.Rect([float(v) for v in del_bbox])
                    page.add_redact_annot(rect, fill=(1, 1, 1))
                except (TypeError, ValueError):
                    continue
        page.apply_redactions()

        for edit in edits:
            if not isinstance(edit, dict):
                continue
            bbox = edit.get('new_bbox')
            if not (isinstance(bbox, (list, tuple)) and len(bbox) == 4):
                continue

            raw_font = str(edit.get('fontFamily') or edit.get('fontFamilly') or 'helv').lower()
            font_css = FONT_FAMILY_MAP.get(raw_font, FONT_FAMILY_MAP['helv'])

            try:
                fontsize = max(6.0, min(144.0, float(edit.get('fontSize', 12))))
                b_vals = [float(v) for v in bbox]
            except (TypeError, ValueError):
                continue

            color_hex = str(edit.get('color', '#000000')).lstrip('#')
            if not HEX_COLOR_RE.match(color_hex):
                color_hex = '000000'

            safe_html_inner = sanitize_inline_html(edit.get('html'), edit.get('text', ''))
            css = f"div {{ font-family: {font_css}; font-size: {fontsize}px; color: #{color_hex}; }}"
            html = f"<div>{safe_html_inner}</div>"

            try:
                y_offset = fontsize * 0.2
                rect = fitz.Rect(b_vals[0], b_vals[1], b_vals[2] + 200, b_vals[3] + y_offset + 50)
                page.insert_htmlbox(rect, html, css=css)
            except Exception as exc:
                logger.warning("Error inserting edited text: %s", exc)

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
