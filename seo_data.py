"""Centralized SEO metadata, FAQs, How-To guides, and internal links for DocBind."""

HOME_SEO = {
    'title': 'DocBind - Free Online PDF Tools | Merge, Split, Convert & Protect PDF',
    'description': (
        'Use DocBind to merge PDF, split PDF, convert PDF to Word, Excel, PPT, JPG, '
        'run OCR, add watermarks, page numbers, and protect PDFs online for free. '
        'Fast, private, no sign-up required.'
    ),
    'keywords': (
        'free pdf tools, online pdf toolkit, merge pdf, split pdf, pdf to word, word to pdf, '
        'pdf to excel, excel to pdf, pdf to ppt, ppt to pdf, pdf to jpg, jpg to pdf, '
        'protect pdf, unlock pdf, pdf watermark, add page numbers to pdf, pdf ocr, '
        'rearrange pdf pages, remove pdf pages, add pages to pdf, ilovepdf alternative, smallpdf alternative'
    ),
    'name': 'DocBind PDF Toolkit',
    'noindex': False,
    'faqs': [
        (
            'Is DocBind completely free to use?',
            'Yes. All 19 PDF utilities—including Merge PDF, Split PDF, PDF to Word, PDF to Excel, PDF to JPG, OCR, Watermark, Page Numbers, and Password Protection—are free to use with no sign-up or hidden fees.',
        ),
        (
            'Are my uploaded PDF files stored on your server?',
            'No. Server-side uploads are processed in memory or isolated temporary folders and automatically deleted right after your download finishes. Tools like Excel to PDF and OCR run directly in your browser.',
        ),
        (
            'What is the maximum file size supported?',
            'You can upload files up to 16 MB per request. For larger PDFs, split the document into smaller parts first using our free Split PDF tool.',
        ),
        (
            'Can I merge or convert password-protected PDFs?',
            'Encrypted PDFs must be unlocked first using our Unlock PDF tool (with the valid password) before running merge, split, or conversion tools.',
        ),
    ],
}

STATIC_PAGE_SEO = {
    '/about': {
        'title': 'About Us - DocBind Free Online PDF Toolkit',
        'description': 'Learn about DocBind, our privacy-first mission, and how we offer fast, free online PDF tools without accounts or software downloads.',
        'keywords': 'about docbind, free pdf tools company, online document toolkit, privacy first pdf tools',
        'name': 'About Us',
        'noindex': False,
    },
    '/contact': {
        'title': 'Contact Us - DocBind Support & Feedback',
        'description': 'Contact the DocBind team for support, bug reports, feature suggestions, or privacy questions.',
        'keywords': 'contact docbind, pdf tool support, docbind email, feedback',
        'name': 'Contact Us',
        'noindex': False,
    },
    '/privacy-policy': {
        'title': 'Privacy Policy - DocBind',
        'description': 'Read the DocBind Privacy Policy explaining temporary file processing, browser-side OCR, cookies, and Google AdSense disclosures.',
        'keywords': 'docbind privacy policy, pdf privacy, file deletion policy, cookies policy',
        'name': 'Privacy Policy',
        'noindex': False,
    },
    '/terms': {
        'title': 'Terms & Conditions - DocBind',
        'description': 'Review the Terms & Conditions for using DocBind online PDF tools, conversions, and utilities.',
        'keywords': 'docbind terms and conditions, terms of service, pdf tool usage policy',
        'name': 'Terms & Conditions',
        'noindex': False,
    },
    '/disclaimer': {
        'title': 'Disclaimer - DocBind',
        'description': 'Read the DocBind disclaimer covering document conversion accuracy, OCR results, and third-party advertisements.',
        'keywords': 'docbind disclaimer, pdf conversion disclaimer',
        'name': 'Disclaimer',
        'noindex': False,
    },
}

TOOLS_SEO = {
    '/compress-pdf': {
        'name': 'Compress PDF to Exact KB',
        'title': 'Compress PDF to Exact KB Online Free (50KB, 100KB, 200KB, 500KB) | DocBind',
        'description': 'Compress PDF to an exact target size (50KB, 100KB, 200KB, 500KB, or custom KB) online for free. Smart multi-pass compression keeps text sharp—no sign-up, no watermark.',
        'keywords': 'compress pdf, compress pdf to 100kb, compress pdf to 200kb, compress pdf to 50kb, compress pdf to 500kb, reduce pdf size exact kb, pdf compressor online free, shrink pdf file size, compress pdf for govt form, compress pdf without losing quality',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF file you want to shrink (up to 16 MB).',
            'Pick a quick preset (50 KB, 100 KB, 200 KB, 500 KB) or type your own exact custom KB target.',
            'Click Compress PDF — DocBind tries lossless cleanup first, then smart image compression so text stays sharp.',
            'Check the Before → After size saved and click Download Compressed PDF.',
        ],
        'features': [
            ('Exact Target KB', 'Stop guessing Low/Medium/High—set 50KB, 100KB, 200KB, 500KB, or any custom KB limit.'),
            ('Smart Quality Ladder', 'Compresses embedded images first so selectable text and headings stay crisp.'),
            ('Private & Free', 'No login, no watermark, and files are deleted right after compression.'),
        ],
        'faqs': [
            ('Can I compress a PDF to an exact size like 100 KB or 200 KB?', 'Yes. Choose one of the preset buttons or type any custom KB target between 10 KB and 16384 KB and DocBind optimizes the file to fit under that limit.'),
            ('Will compressing a PDF blur my text?', 'DocBind always tries lossless cleanup and smart image compression first, keeping vector text sharp. Rasterization is only used as a last resort for extreme targets.'),
            ('Why could a large multi-page PDF not reach 50 KB?', 'If a PDF has many pages or dense high-res scans, hitting 50 KB may exceed the smallest readable limit. DocBind still delivers the smallest achievable file and tells you clearly.'),
            ('Is it safe to compress resumes, marksheets, or bank statements?', 'Yes. Files are processed in memory without permanent storage or watermarks.'),
        ],
        'related': [('/compress-pdf-to-100kb', 'Compress to 100 KB'), ('/compress-pdf-to-200kb', 'Compress to 200 KB'), ('/compress-pdf-to-50kb', 'Compress to 50 KB'), ('/split', 'Split PDF')],
    },
    '/compress-pdf-to-50kb': {
        'name': 'Compress PDF to 50KB',
        'title': 'Compress PDF to 50KB Online Free - Reduce PDF Under 50KB | DocBind',
        'description': 'Compress PDF under 50KB online for free for govt forms, signatures, certificates, and online portals. Fast, private, no sign-up, no watermark.',
        'keywords': 'compress pdf to 50kb, reduce pdf size to 50kb, pdf under 50kb online free, compress pdf below 50kb, ssc pdf compressor 50kb, signature pdf under 50kb',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your PDF document (50 KB target is already pre-selected for you).',
            'Keep 50 KB selected or adjust to another custom size if your portal asks for a different limit.',
            'Click Compress PDF and wait a couple of seconds for smart multi-pass optimization.',
            'Verify the new file size under 50 KB and download instantly.',
        ],
        'features': [
            ('Pre-Set for 50 KB Portals', 'Ready immediately for strict online forms, signatures, and certificates.'),
            ('Multi-Pass Optimization', 'Applies lossless deflate, image resizing, and fallback compression if needed.'),
            ('No Watermark or Login', 'Download your form-ready PDF cleanly with zero sign-up barriers.'),
        ],
        'faqs': [
            ('Which documents usually require a PDF under 50 KB?', 'Online application portals often require single-page signatures, photos, or compact certificates under 50 KB.'),
            ('What if my PDF has multiple pages and stays above 50 KB?', 'Try splitting out only the required page first with Split PDF, then compress that single page to 50 KB.'),
            ('Are my uploaded documents saved?', 'No. All files are processed in memory and discarded immediately after download.'),
        ],
        'related': [('/compress-pdf-to-100kb', 'Compress to 100 KB'), ('/compress-pdf-to-200kb', 'Compress to 200 KB'), ('/split', 'Split PDF'), ('/jpg-to-pdf', 'JPG to PDF')],
    },
    '/compress-pdf-to-100kb': {
        'name': 'Compress PDF to 100KB',
        'title': 'Compress PDF to 100KB Online Free - Reduce PDF Under 100KB | DocBind',
        'description': 'Reduce PDF size under 100KB online for free. Ideal for SSC, UPSC, IBPS, NEET, PAN, passport, and college admission portals. Instant, private, no watermark.',
        'keywords': 'compress pdf to 100kb, reduce pdf size under 100kb, pdf compressor 100kb online free, ssc pdf 100kb, upsc pdf compress 100kb, marksheet pdf under 100kb, govt job form pdf compressor',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your marksheet, certificate, ID proof, or document PDF.',
            '100 KB is already selected—click Compress PDF right away (or adjust KB if needed).',
            'DocBind automatically optimizes your PDF to fit cleanly under 100 KB.',
            'Review the size reduction stats and download your upload-ready PDF.',
        ],
        'features': [
            ('Built for Exam & Govt Forms', '100 KB preset matches common SSC, UPSC, IBPS, NEET, and state portal limits.'),
            ('Text Clarity Preserved', 'Tries lossless & embedded-image compression before ever rasterizing pages.'),
            ('Fast & Unlimited Free', 'No hourly task blocks or mandatory accounts required.'),
        ],
        'faqs': [
            ('How do I compress a marksheet or certificate PDF to under 100 KB?', 'Upload the PDF on this page—100 KB is pre-selected—click Compress PDF, and download the shrunk file.'),
            ('Will my compressed PDF be accepted on SSC/UPSC/PAN portals?', 'Yes. Output files are standard, unlocked PDFs optimized to stay below 100 KB (102,400 bytes).'),
            ('What if the file is still larger than 100 KB?', 'Check the number of pages—splitting out only the needed page with Split PDF usually brings it comfortably under 100 KB.'),
        ],
        'related': [('/compress-pdf-to-50kb', 'Compress to 50 KB'), ('/compress-pdf-to-200kb', 'Compress to 200 KB'), ('/compress-pdf-to-500kb', 'Compress to 500 KB'), ('/jpg-to-pdf', 'JPG to PDF')],
    },
    '/compress-pdf-to-200kb': {
        'name': 'Compress PDF to 200KB',
        'title': 'Compress PDF to 200KB Online Free - Reduce PDF Under 200KB | DocBind',
        'description': 'Compress PDF files under 200KB online for free. Great for resumes, cover letters, job portals, university forms, and email uploads with crisp text quality.',
        'keywords': 'compress pdf to 200kb, reduce pdf size under 200kb, resume pdf compress 200kb, pdf compressor 200kb online free, compress pdf below 200kb, job portal pdf compressor',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your resume, portfolio page, application form, or scanned PDF.',
            '200 KB is pre-selected—click Compress PDF to start smart optimization.',
            'See exact original vs. compressed KB and percentage saved.',
            'Download your crisp under-200 KB PDF ready to submit.',
        ],
        'features': [
            ('Resume & Portal Ready', '200 KB hits the sweet spot for sharp readable text and fast portal uploads.'),
            ('Lossless First Approach', 'Shrinks metadata and images smartly before touching page rendering.'),
            ('Zero Sign-Up Needed', 'Get your file compressed in seconds without creating an account.'),
        ],
        'faqs': [
            ('Is 200 KB good for a resume PDF?', 'Yes. A 1–2 page resume under 200 KB keeps fonts razor sharp while passing strict job portal upload limits.'),
            ('Will links inside my resume PDF still work?', 'If DocBind meets 200 KB using lossless or smart image compression, all links and selectable text stay completely intact.'),
            ('Can I compress multiple PDFs one after another for free?', 'Yes—just click Compress Another after downloading your file.'),
        ],
        'related': [('/compress-pdf-to-100kb', 'Compress to 100 KB'), ('/compress-pdf-to-500kb', 'Compress to 500 KB'), ('/word-to-pdf', 'Word to PDF'), ('/merge', 'Merge PDF')],
    },
    '/compress-pdf-to-500kb': {
        'name': 'Compress PDF to 500KB',
        'title': 'Compress PDF to 500KB Online Free - Reduce PDF Under 500KB | DocBind',
        'description': 'Reduce large PDF files under 500KB online for free while keeping crisp readability. Ideal for official applications, reports, and email attachments.',
        'keywords': 'compress pdf to 500kb, reduce pdf size under 500kb, pdf compressor 500kb online free, shrink pdf below 500kb, email pdf compressor',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your multi-page or image-heavy PDF file (up to 16 MB).',
            '500 KB target is pre-selected—click Compress PDF (or enter a custom size).',
            'Review the before/after size reduction and target status badge.',
            'Download your clean, lightweight under-500 KB PDF.',
        ],
        'features': [
            ('High Visual Fidelity', '500 KB keeps charts, photos, and multi-page reports crisp and professional.'),
            ('Email & Portal Friendly', 'Easily clear 500 KB attachment limits on HR, visa, and university portals.'),
            ('No Account Required', 'Fast compression with automatic cleanup and zero watermarks.'),
        ],
        'faqs': [
            ('Can I compress a 5 MB scanned PDF down to 500 KB?', 'In most cases yes—DocBind progressively optimizes embedded images and DPI until the file lands under 500 KB.'),
            ('Does 500 KB keep photos and signatures readable?', 'Yes. Compared to 50 KB or 100 KB targets, 500 KB preserves substantially higher image clarity.'),
            ('Can I switch to another target like 200 KB or 100 KB?', 'Yes. Just click any preset chip above the Compress button before running compression.'),
        ],
        'related': [('/compress-pdf-to-200kb', 'Compress to 200 KB'), ('/compress-pdf-to-100kb', 'Compress to 100 KB'), ('/compress-pdf', 'Custom KB Compressor'), ('/protect-pdf', 'Protect PDF')],
    },
    '/id-card-to-pdf': {
        'name': 'ID Card Front & Back to A4 PDF',
        'title': 'ID Card Front and Back to Single A4 PDF Free - Aadhaar, PAN, Voter ID | DocBind',
        'description': 'Combine front and back of any ID card (Aadhaar, PAN, Voter ID, Driving License, College ID) onto a single print-ready A4 PDF online for free. Rotate, label, B&W mode, no watermark.',
        'keywords': 'id card front and back to single a4 pdf, aadhaar card front back one page pdf, pan card print pdf, voter id front back a4 pdf, driving license pdf merge single page, id card pdf maker online free, cyber cafe id card print tool',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the Front Side of your ID card (JPG, PNG, WEBP, or PDF) and optionally the Back Side.',
            'Rotate any sideways phone photo using the built-in 90° Rotate button.',
            'Choose Vertical (Top & Bottom) or Horizontal (Side by Side) layout, Card Size, dashed cut border, labels, or B&W print mode.',
            'Click Generate A4 PDF to download your crisp, print-ready single-page A4 document.',
        ],
        'features': [
            ('Print-Ready A4 Layout', 'Supports exact CR80 standard card size, large readable size, or auto-fit margins on A4.'),
            ('Images & PDFs Supported', 'Mix JPG/PNG photos with PDF e-cards—EXIF phone rotation is fixed automatically.'),
            ('Cyber-Cafe & Office Ready', 'Optional dashed cut lines, Front/Back labels, custom title, and B&W photocopy mode.'),
        ],
        'faqs': [
            ('Can I put Aadhaar or PAN card front and back on one A4 page?', 'Yes. Upload both sides, choose Vertical or Horizontal layout, and DocBind generates a clean print-ready A4 PDF in seconds.'),
            ('What if my phone photo is rotated sideways?', 'Click the Rotate 90° button right underneath the card preview before generating the PDF.'),
            ('Are my ID card photos saved on your server?', 'Never. Images are processed in memory and immediately discarded after generating your PDF download.'),
            ('Can I compress the resulting ID card PDF under 100 KB or 200 KB?', 'Yes! Right after downloading, pass it through our Compress PDF to Exact KB tool for any portal limit.'),
        ],
        'related': [('/compress-pdf-to-100kb', 'Compress to 100 KB'), ('/compress-pdf-to-200kb', 'Compress to 200 KB'), ('/jpg-to-pdf', 'JPG to PDF'), ('/protect-pdf', 'Protect PDF')],
    },
    '/sign-pdf': {
        'name': 'Sign PDF (e-Sign)',
        'title': 'Sign PDF Online Free - Draw, Type or Upload Signature | DocBind',
        'description': 'e-Sign PDF documents online for free. Draw your signature, type a stylish signature, or upload a signature photo (auto transparent background), place it anywhere, and download without watermark.',
        'keywords': 'sign pdf online free, e-sign pdf free, draw signature on pdf, add signature to pdf, upload signature pdf, transparent signature pdf, sign contract pdf without watermark, electronic signature tool free',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF document you need to sign (contracts, offer letters, forms, or agreements).',
            'Create your signature by Drawing on the pad, Typing your name, or Uploading a signature photo (white background auto-removed).',
            'Click Place Signature on Page, drag it to the exact spot, and resize with the corner handle.',
            'Click Sign & Download PDF to get your signed file with original design 100% preserved.',
        ],
        'features': [
            ('Draw, Type or Upload', 'Smooth touch/mouse pad, cursive typed signatures, or image upload with transparent background cleanup.'),
            ('Multi-Page Placement', 'Add initials on page 1, full signature on the last page, or stamp the current date anytime.'),
            ('100% Design Preserved', 'Original page size, fonts, borders, and links stay untouched—zero watermarks.'),
        ],
        'faqs': [
            ('Can I upload a photo of my signature written on white paper?', 'Yes! Turn on Remove White Background when uploading and DocBind turns the paper transparent so only your ink appears on the PDF.'),
            ('Can I sign multiple pages in the same PDF?', 'Yes. Navigate to any page using Prev/Next and click Place Signature on Page as many times as needed.'),
            ('Are my PDF and signature stored anywhere?', 'No. Everything is applied in memory on export and discarded immediately.'),
            ('Does signing change my PDF fonts or layout?', 'No. Your original PDF stays completely intact with only the signature overlaid cleanly.'),
        ],
        'related': [('/edit', 'Edit PDF'), ('/protect-pdf', 'Protect PDF'), ('/watermark', 'Watermark PDF'), ('/compress-pdf', 'Compress PDF')],
    },
    '/edit': {
        'name': 'Edit PDF',
        'title': 'Edit PDF Online Free - Preserve Font, Size & Design | DocBind',
        'description': 'Edit PDF text online for free while preserving original page size, font style, colors, backgrounds, and images. Add, move, restyle, or delete text with no watermark.',
        'keywords': 'edit pdf online free, pdf editor without watermark, edit text in pdf, modify pdf online, change text in pdf preserve design, free pdf editor no sign up, add text to pdf',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF file you want to edit (up to 16 MB).',
            'Click any existing text block to edit words in place, drag the Move handle to reposition it, or click Add Text.',
            'Adjust font family, exact pt size, color, Bold, Italic, Underline, or delete unwanted text using the top toolbar.',
            'Click Export PDF — untouched text, fonts, backgrounds, borders, and images stay 100% preserved.',
        ],
        'features': [
            ('Preserves Original Design', 'Removes only edited text glyphs without drawing white boxes over colored backgrounds or images.'),
            ('Matches Font, Size & Color', 'Automatically detects original PDF font family, bold/italic weight, pt size, and hex color.'),
            ('Clean & Watermark-Free', 'Edit multi-page documents, undo changes, delete pages, and export clean PDFs for free.'),
        ],
        'faqs': [
            ('Will editing a PDF change the page size or break my background design?', 'No. DocBind preserves exact original PDF page dimensions and uses non-destructive text redaction so backgrounds, borders, tables, and images stay untouched.'),
            ('Do untouched words and paragraphs stay in the original font?', 'Yes. Only text blocks you actually edit, move, or delete are touched—everything else remains 100% identical to your original file.'),
            ('Can I edit text on colored resumes, flyers, or letterheads?', 'Yes. Unlike basic editors that paint white rectangles, DocBind strips only the text glyphs so your underlying background color remains intact.'),
            ('Can I add new text or delete unwanted pages?', 'Yes. Click Add Text to place new text anywhere, or use Delete Page in the bottom bar to remove an unwanted page.'),
        ],
        'related': [('/compress-pdf', 'Compress PDF'), ('/watermark', 'Watermark PDF'), ('/page-number', 'Number PDF'), ('/merge', 'Merge PDF')],
    },
    '/merge': {
        'name': 'Merge PDF',
        'title': 'Merge PDF Online Free - Combine Multiple PDF Files | DocBind',
        'description': 'Merge PDF files online for free in seconds. Combine multiple PDFs in any order, pick custom page ranges like 1-3, 5, drag to reorder, and download instantly without sign-up.',
        'keywords': 'merge pdf, combine pdf, join pdf files, merge pdf online free, pdf merger, combine multiple pdfs into one, pdf binder, merge pdf pages, merge pdf without watermark, free pdf combiner',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload two or more PDF files using the Choose PDF buttons (click Add Another Document for extra files).',
            'Optionally specify custom page ranges like 1-3, 5 to include only selected pages from each document.',
            'Drag the grip icon to arrange documents in the exact order you want.',
            'Click Merge PDFs to download your single combined PDF file immediately.',
        ],
        'features': [
            ('Custom Page Ranges', 'Combine full files or cherry-pick specific pages like 1-4, 7 from each PDF.'),
            ('Drag-and-Drop Order', 'Reorder PDFs visually before merging so your final file flows cleanly.'),
            ('Zero Quality Loss', 'Vector text, images, and formatting are preserved cleanly without re-compression blur.'),
        ],
        'faqs': [
            ('How many PDF files can I merge at once?', 'You can add as many PDF documents as needed within the 16 MB total upload limit per request.'),
            ('Can I merge only specific pages from each PDF?', 'Yes. Enter page numbers or ranges such as 1-3, 5 in the Pages field beside any PDF block before clicking Merge PDFs.'),
            ('Does merging PDFs reduce quality or add a watermark?', 'No. DocBind preserves original page quality and never stamps a watermark on your merged file.'),
            ('Can I merge password-protected PDFs?', 'Unlock encrypted PDFs first with the Unlock PDF tool (using the valid password), then merge them normally.'),
        ],
        'related': [('/split', 'Split PDF'), ('/rearrange', 'Rearrange Pages'), ('/add-pages', 'Add Pages'), ('/page-number', 'Number PDF')],
    },
    '/split': {
        'name': 'Split PDF',
        'title': 'Split PDF Online Free - Extract Pages from PDF | DocBind',
        'description': 'Split PDF files online for free. Extract specific pages or ranges (1-4, 7) or separate every page into individual PDFs in a ZIP download. Fast, secure, no sign-up.',
        'keywords': 'split pdf, split pdf online free, extract pdf pages, separate pdf pages, pdf splitter, divide pdf, split pdf by page range, cut pdf pages, break pdf into single pages, free pdf extractor',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF file you want to split by clicking or dragging it into the upload box.',
            'Enter pages or ranges to extract (for example 1-4, 7) or leave it blank to split every page individually.',
            'Click Split PDF to process your document instantly.',
            'Download your extracted PDF or a ZIP archive containing every individual page.',
        ],
        'features': [
            ('Range Extraction', 'Pull out exact chapters or pages like 1-5, 9 into one clean PDF file.'),
            ('Split Every Page', 'Leave the range blank to burst the entire document into single-page PDFs inside a ZIP.'),
            ('Private & Fast', 'Files are split in memory without permanent storage or watermarks.'),
        ],
        'faqs': [
            ('How do I extract only pages 2 to 5 from a PDF?', 'Upload your PDF, type 2-5 in the Pages to Extract box, and click Split PDF.'),
            ('How do I split a PDF into individual one-page files?', 'Leave the Pages to Extract box empty and click Split PDF to download a ZIP containing page_1.pdf, page_2.pdf, and so on.'),
            ('Will splitting affect text searchability or image sharpness?', 'No. All original fonts, links, selectable text, and images stay completely intact.'),
            ('How can I combine extracted pages back together?', 'Use our Merge PDF tool anytime to rejoin split pages in any custom order.'),
        ],
        'related': [('/merge', 'Merge PDF'), ('/remove-pages', 'Remove Pages'), ('/rearrange', 'Rearrange Pages'), ('/page-number', 'Number PDF')],
    },
    '/page-number': {
        'name': 'Add Page Numbers',
        'title': 'Add Page Numbers to PDF Online Free - Number PDF Pages | DocBind',
        'description': 'Add custom page numbers to PDF documents online for free. Choose position, starting number, prefix (e.g. Page 1), font size, color, and skip cover pages easily.',
        'keywords': 'add page numbers to pdf, number pdf online free, pdf page numbering, insert page numbers pdf, bates numbering pdf, skip cover page pdf number, custom page numbers pdf',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF document you want to number.',
            'Set the page range (type 2- to skip a cover page), prefix (e.g. Page ), and starting number.',
            'Pick your preferred position (Bottom Center, Bottom Right, or Top Right), font size, and color.',
            'Click Add Page Numbers and download your numbered PDF immediately.',
        ],
        'features': [
            ('Skip Cover Pages', 'Use ranges like 2- so numbering starts cleanly after your title page.'),
            ('Custom Prefix & Start', 'Add prefixes like "Page " or "Section A-" and begin counting from any number.'),
            ('Clean Placement', 'Choose Bottom Center, Bottom Right, or Top Right with custom font size and color.'),
        ],
        'faqs': [
            ('How do I skip numbering on the first page (cover page)?', 'Enter 2- in the Pages to Number field and keep Start Counting At set to 1.'),
            ('Can I start numbering from a number other than 1?', 'Yes. Set Start Counting At to any integer—useful for multi-part reports or books.'),
            ('Can I change the color and size of the page numbers?', 'Yes. Use the Size input and Color picker before generating your PDF.'),
        ],
        'related': [('/watermark', 'Watermark PDF'), ('/merge', 'Merge PDF'), ('/rearrange', 'Rearrange Pages'), ('/split', 'Split PDF')],
    },
    '/add-pages': {
        'name': 'Add Pages to PDF',
        'title': 'Add Pages to PDF Online Free - Insert PDF or Images | DocBind',
        'description': 'Insert PDF pages or images (JPG, PNG, TIFF) into an existing PDF at the start, end, or before any custom page number. Free online PDF page inserter.',
        'keywords': 'add pages to pdf, insert pages into pdf, insert image into pdf, append pdf pages, add blank or pdf page, combine image with pdf, pdf page inserter free',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your main PDF document in the first box.',
            'Upload the PDF or image file (JPG, PNG, TIFF) you want to insert in the second box.',
            'Choose whether to insert At the End, At the Start, or before a Custom Page number.',
            'Click Insert Media to download the updated PDF immediately.',
        ],
        'features': [
            ('Insert PDFs or Images', 'Add multi-page PDFs or single JPG/PNG/TIFF images directly into your file.'),
            ('Exact Placement', 'Drop new pages at the beginning, end, or right before any specific page number.'),
            ('No Re-editing Needed', 'Preserves existing pages cleanly without distorting layout.'),
        ],
        'faqs': [
            ('Can I insert a JPG or PNG photo into a PDF?', 'Yes. Images are automatically converted to a PDF page and placed at your selected position.'),
            ('How do I insert pages in the middle of a PDF?', 'Select Custom Page and enter the page number where the new content should appear before.'),
            ('Is there any watermark on the updated PDF?', 'Never. Your expanded PDF downloads completely clean and free.'),
        ],
        'related': [('/merge', 'Merge PDF'), ('/remove-pages', 'Remove Pages'), ('/rearrange', 'Rearrange Pages'), ('/jpg-to-pdf', 'JPG to PDF')],
    },
    '/remove-pages': {
        'name': 'Remove PDF Pages',
        'title': 'Remove Pages from PDF Online Free - Delete PDF Pages | DocBind',
        'description': 'Delete unwanted pages from any PDF online for free. Remove single pages or ranges like 1, 3-5, 10 instantly with zero quality loss and no sign-up.',
        'keywords': 'remove pages from pdf, delete pdf pages online free, pdf page remover, erase pdf pages, cut pages from pdf, delete single page pdf, trim pdf online',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF document containing pages you want to delete.',
            'Enter the page numbers or ranges to remove (e.g. 1, 3-5, 10).',
            'Click Remove Pages to strip those pages out of the document.',
            'Download your smaller, cleaner PDF right away.',
        ],
        'features': [
            ('Flexible Ranges', 'Delete single pages, multiple scattered pages, or continuous ranges in one go.'),
            ('Original Quality Kept', 'Remaining pages keep crisp text, vector graphics, and embedded links.'),
            ('Instant Cleanup', 'Uploaded documents are deleted immediately after processing.'),
        ],
        'faqs': [
            ('Can I delete multiple non-consecutive pages at once?', 'Yes. Use commas and ranges such as 1, 4, 7-9 to remove all unwanted pages in a single step.'),
            ('What happens if I accidentally enter all pages?', 'DocBind stops you with an error so you cannot generate an empty PDF file.'),
            ('Does removing pages reduce the file size?', 'Yes, stripping unnecessary pages (especially image-heavy ones) shrinks your final PDF size.'),
        ],
        'related': [('/split', 'Split PDF'), ('/rearrange', 'Rearrange Pages'), ('/add-pages', 'Add Pages'), ('/merge', 'Merge PDF')],
    },
    '/rearrange': {
        'name': 'Rearrange PDF Pages',
        'title': 'Rearrange PDF Pages Online Free - Reorder PDF Visually | DocBind',
        'description': 'Reorder PDF pages visually using drag-and-drop thumbnails. Rearrange, organize, and sort pages in any PDF online for free—fast and private.',
        'keywords': 'rearrange pdf pages, reorder pdf pages online free, organize pdf, sort pdf pages, move pdf pages, drag and drop pdf reorder, pdf page organizer',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload your PDF file to generate crisp thumbnail previews of every page.',
            'Drag and drop page thumbnails into the new sequence you want.',
            'Verify the visual order across the grid.',
            'Click Save Order to export and download your reorganized PDF.',
        ],
        'features': [
            ('Visual Thumbnails', 'See every page preview before saving so you never misplace a slide or sheet.'),
            ('Smooth Drag & Drop', 'Works cleanly with mouse or touch to sort up to 150 pages effortlessly.'),
            ('Instant Browser Previews', 'Thumbnails render locally in your browser using PDF.js for fast speed.'),
        ],
        'faqs': [
            ('How many pages can I reorder visually?', 'You can visually rearrange PDFs up to 150 pages to keep browser preview scrolling fast and smooth.'),
            ('Do page numbers on the thumbnails change while dragging?', 'Original page numbers stay visible so you can track exactly where each page moved.'),
            ('Are hyperlinks and text preserved after reordering?', 'Yes. Only the page order changes—text, fonts, and images stay sharp.'),
        ],
        'related': [('/remove-pages', 'Remove Pages'), ('/add-pages', 'Add Pages'), ('/merge', 'Merge PDF'), ('/page-number', 'Number PDF')],
    },
    '/watermark': {
        'name': 'Watermark PDF',
        'title': 'Add Watermark to PDF Online Free - Text Stamp PDF | DocBind',
        'description': 'Add custom text watermarks to PDF files online for free. Control watermark text, opacity, font size, and position (top, center, bottom) in seconds.',
        'keywords': 'watermark pdf, add watermark to pdf online free, stamp pdf, confidential watermark pdf, draft watermark pdf, pdf text watermark, protect document watermark',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload the PDF document you want to stamp.',
            'Enter your watermark text such as CONFIDENTIAL, DRAFT, or your company name.',
            'Adjust Position (Center, Top, or Bottom), Font Size, and Opacity.',
            'Click Add Watermark to download your stamped PDF.',
        ],
        'features': [
            ('Adjustable Opacity', 'Dial transparency from subtle background marks (0.1) to bold stamps (1.0).'),
            ('Multi-Page Stamping', 'Applies your text watermark consistently across every page of the PDF.'),
            ('Flexible Placement', 'Position stamps cleanly at the Top, Center, or Bottom of every page.'),
        ],
        'faqs': [
            ('Does the watermark apply to all pages automatically?', 'Yes. Every page in the uploaded PDF receives the same centered, styled text watermark.'),
            ('What opacity works best for a readable background watermark?', 'Between 0.2 and 0.4 keeps underlying text easy to read while clearly showing your stamp.'),
            ('Should I also password-protect confidential PDFs?', 'Yes! Combine a visible watermark with our Protect PDF tool (AES-256 encryption) for stronger security.'),
        ],
        'related': [('/protect-pdf', 'Protect PDF'), ('/page-number', 'Number PDF'), ('/merge', 'Merge PDF'), ('/unprotect-pdf', 'Unlock PDF')],
    },
    '/protect-pdf': {
        'name': 'Protect PDF',
        'title': 'Protect PDF with Password Online Free - AES-256 Encrypt | DocBind',
        'description': 'Password-protect PDF files online for free with strong AES-256 encryption. Lock sensitive documents from unauthorized viewing without installing software.',
        'keywords': 'protect pdf, password protect pdf online free, encrypt pdf, lock pdf file, secure pdf with password, aes 256 pdf encryption, add password to pdf',
        'category': 'SecurityApplication',
        'how_to': [
            'Upload the PDF file you want to lock.',
            'Type a strong, memorable password (use the eye icon to verify it).',
            'Click Protect PDF to encrypt the file using AES-256.',
            'Download your password-protected PDF and store the password safely.',
        ],
        'features': [
            ('AES-256 Encryption', 'Industry-standard strong encryption protects documents from unauthorized opening.'),
            ('No Password Storage', 'Your password is used only for encryption and is never logged or saved.'),
            ('Works Everywhere', 'Locked PDFs open securely in Adobe Reader, Chrome, Preview, and mobile viewers.'),
        ],
        'faqs': [
            ('What encryption strength does DocBind use?', 'DocBind encrypts your PDF with AES-256, one of the strongest standards supported by PDF readers.'),
            ('Can you recover my password if I forget it?', 'No. We never store passwords, so make sure you keep a secure copy of the password you choose.'),
            ('How do I remove the password later?', 'Upload the locked file to our Unlock PDF tool and enter the original password.'),
        ],
        'related': [('/unprotect-pdf', 'Unlock PDF'), ('/watermark', 'Watermark PDF'), ('/merge', 'Merge PDF'), ('/split', 'Split PDF')],
    },
    '/unprotect-pdf': {
        'name': 'Unlock PDF',
        'title': 'Unlock PDF Online Free - Remove PDF Password | DocBind',
        'description': 'Remove password protection from your own PDF files online for free (original password required). Instantly decrypt and save an unlocked PDF.',
        'keywords': 'unlock pdf, remove pdf password online free, decrypt pdf, unprotect pdf, unlock password protected pdf, save pdf without password',
        'category': 'SecurityApplication',
        'how_to': [
            'Upload your password-protected PDF file.',
            'Enter the original password used to lock the document.',
            'Click Unlock PDF to decrypt and remove the password requirement.',
            'Download your unlocked PDF ready for editing, merging, or printing.',
        ],
        'features': [
            ('Permanent Unlock', 'Exports an unencrypted copy so you do not have to re-type the password every time.'),
            ('Safe & Authorized', 'Only unlocks files when you supply the valid original password.'),
            ('Private Handling', 'Files and passwords are processed strictly in memory and never retained.'),
        ],
        'faqs': [
            ('Can this tool crack a PDF if I forgot the password?', 'No. For security and legal reasons, you must know and enter the valid password to unlock a PDF.'),
            ('Why do I need to unlock a PDF before merging or converting?', 'Most PDF processors cannot read encrypted pages until the password protection is removed.'),
            ('Will unlocking change the content or layout of my PDF?', 'No. Every page, font, image, and annotation remains identical to the original.'),
        ],
        'related': [('/protect-pdf', 'Protect PDF'), ('/merge', 'Merge PDF'), ('/pdf-to-word', 'PDF to Word'), ('/watermark', 'Watermark PDF')],
    },
    '/pdf-to-word': {
        'name': 'PDF to Word',
        'title': 'PDF to Word Converter Online Free - PDF to DOCX | DocBind',
        'description': 'Convert PDF to editable Word (DOCX) online for free. Keep layouts, paragraphs, and tables intact with fast, accurate conversion and no sign-up.',
        'keywords': 'pdf to word, pdf to docx converter online free, convert pdf to word editable, pdf to doc free, turn pdf into word document, pdf to word converter without email',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more PDF files you want to edit in Microsoft Word or Google Docs.',
            'Review the selected file list and add more files if needed.',
            'Click Convert to Word to convert each PDF into a clean .docx document.',
            'Download your Word file (or ZIP archive for multiple files) automatically.',
        ],
        'features': [
            ('Editable DOCX Output', 'Opens cleanly in Microsoft Word, LibreOffice Writer, and Google Docs.'),
            ('Layout Preservation', 'Preserves headings, paragraphs, images, and basic tables where possible.'),
            ('Batch Conversion', 'Convert multiple PDFs together and download everything in a single ZIP.'),
        ],
        'faqs': [
            ('Is the converted Word file fully editable?', 'Yes, text-based PDFs convert into standard .docx documents you can edit directly.'),
            ('What about scanned PDFs containing only images?', 'Run scanned PDFs through our PDF to OCR tool first to extract searchable, copyable text.'),
            ('Can I convert multiple PDFs to Word at once?', 'Yes. Upload multiple files together and DocBind bundles all converted .docx files into a ZIP download.'),
        ],
        'related': [('/word-to-pdf', 'Word to PDF'), ('/pdf-to-excel', 'PDF to Excel'), ('/pdf-to-ocr', 'PDF to OCR'), ('/pdf-to-ppt', 'PDF to PPT')],
    },
    '/word-to-pdf': {
        'name': 'Word to PDF',
        'title': 'Word to PDF Converter Online Free - DOC & DOCX to PDF | DocBind',
        'description': 'Convert Word documents (DOC, DOCX) to crisp, print-ready PDF files online for free. Preserve fonts, layout, and formatting for easy sharing.',
        'keywords': 'word to pdf, docx to pdf converter online free, doc to pdf, convert word document to pdf, save word as pdf online, resume word to pdf free',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more .doc or .docx Word documents.',
            'Check the list of files and add extra documents if converting in bulk.',
            'Click Convert to PDF to render each document into a universal PDF.',
            'Download your converted PDF (or ZIP archive) right away.',
        ],
        'features': [
            ('Print-Ready Output', 'Share resumes, contracts, and reports that look identical on every screen.'),
            ('DOC & DOCX Support', 'Handles both modern .docx and legacy .doc Word files seamlessly.'),
            ('Powered by LibreOffice', 'Server-side rendering delivers reliable margins, headings, and tables.'),
        ],
        'faqs': [
            ('Will my resume or report keep the same formatting as in Word?', 'Standard fonts and layouts convert cleanly; using common fonts like Arial, Liberation Sans, or Times ensures the closest match.'),
            ('Can I convert multiple Word documents at once?', 'Yes. Upload multiple files and receive all PDFs packaged in one convenient ZIP archive.'),
            ('Are my Word files stored after conversion?', 'No. Temporary files are removed immediately after your PDF is delivered.'),
        ],
        'related': [('/pdf-to-word', 'PDF to Word'), ('/merge', 'Merge PDF'), ('/protect-pdf', 'Protect PDF'), ('/ppt-to-pdf', 'PPT to PDF')],
    },
    '/pdf-to-excel': {
        'name': 'PDF to Excel',
        'title': 'PDF to Excel Converter Online Free - Extract Tables to XLSX | DocBind',
        'description': 'Convert PDF tables to editable Excel (.xlsx) spreadsheets online for free. Automatically detects tables across pages and exports clean sheets.',
        'keywords': 'pdf to excel, pdf to xlsx converter online free, extract tables from pdf to excel, convert bank statement pdf to excel, pdf table extractor, pdf to spreadsheet',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more PDF files containing structured tables.',
            'Verify your file selection and add additional PDFs if needed.',
            'Click Convert to Excel to automatically detect and extract every table.',
            'Download your formatted .xlsx workbook with tables organized into separate sheets.',
        ],
        'features': [
            ('Multi-Table Detection', 'Extracts every detected table per page into its own labeled Excel sheet (P1_T1, P1_T2).'),
            ('Clean XLSX Format', 'Opens natively in Microsoft Excel, Google Sheets, and LibreOffice Calc.'),
            ('Batch Support', 'Convert several PDFs at once and grab them all in one ZIP file.'),
        ],
        'faqs': [
            ('What if a PDF has multiple tables on the same page?', 'DocBind detects and exports every table on each page into separate worksheet tabs so no data is skipped.'),
            ('Does it work on scanned PDFs?', 'No, table extraction works best on digital/text-based PDFs. For scanned images, try PDF to OCR first.'),
            ('What happens if no tables are found in a PDF?', 'An Info sheet is added noting that no structured tables were detected.'),
        ],
        'related': [('/excel-to-pdf', 'Excel to PDF'), ('/pdf-to-word', 'PDF to Word'), ('/pdf-to-ocr', 'PDF to OCR'), ('/split', 'Split PDF')],
    },
    '/excel-to-pdf': {
        'name': 'Excel to PDF',
        'title': 'Excel to PDF Converter Online Free - XLSX, XLS & CSV to PDF | DocBind',
        'description': 'Convert Excel spreadsheets (.xlsx, .xls, .csv) to clean PDF tables online for free right inside your browser. Choose landscape or portrait and table style.',
        'keywords': 'excel to pdf, xlsx to pdf converter online free, xls to pdf, csv to pdf, convert spreadsheet to pdf, excel table to pdf landscape',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload an Excel (.xlsx, .xls) or CSV spreadsheet.',
            'Choose Orientation (Landscape is recommended for wide tables) and Table Theme (Grid, Striped, or Plain).',
            'Click Generate PDF Table to build your document right inside your browser.',
            'Download your crisp, paginated PDF spreadsheet instantly.',
        ],
        'features': [
            ('Browser-Side Speed', 'Processes your spreadsheet directly in the browser for maximum privacy.'),
            ('Landscape & Portrait', 'Pick the best layout so wide columns never get clipped awkwardly.'),
            ('Styled PDF Tables', 'Choose Grid borders, Striped rows, or a clean Plain look.'),
        ],
        'faqs': [
            ('Are my Excel files uploaded to a server?', 'No. This Excel to PDF converter runs directly inside your browser using JavaScript.'),
            ('Which spreadsheet formats are supported?', 'You can convert .xlsx, .xls, and .csv files cleanly into PDF tables.'),
            ('Which orientation should I choose for wide sheets?', 'Use Landscape orientation to fit more columns comfortably per page.'),
        ],
        'related': [('/pdf-to-excel', 'PDF to Excel'), ('/word-to-pdf', 'Word to PDF'), ('/page-number', 'Number PDF'), ('/protect-pdf', 'Protect PDF')],
    },
    '/pdf-to-ppt': {
        'name': 'PDF to PPT',
        'title': 'PDF to PPT Converter Online Free - PDF to PowerPoint (PPTX) | DocBind',
        'description': 'Convert PDF pages into PowerPoint (PPTX) slides online for free. Turn reports and handouts into crisp presentation slides in seconds.',
        'keywords': 'pdf to ppt, pdf to pptx converter online free, convert pdf to powerpoint, turn pdf into slides, pdf to presentation free',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more PDF files you want turned into slides.',
            'Confirm your file list (you can add multiple PDFs in one batch).',
            'Click Convert to PowerPoint to render each PDF page as a sharp slide.',
            'Download your .pptx presentation immediately.',
        ],
        'features': [
            ('High-Resolution Slides', 'Each PDF page is rendered at 2x resolution so charts and text look crisp on projectors.'),
            ('PPTX Universal Format', 'Opens smoothly in PowerPoint, Google Slides, and Keynote.'),
            ('Batch Ready', 'Convert multiple PDFs into separate presentations bundled inside a ZIP.'),
        ],
        'faqs': [
            ('How is each PDF page added to PowerPoint?', 'Each page becomes a high-resolution slide image so layouts, diagrams, and fonts remain 100% faithful.'),
            ('Can I open the output in Google Slides?', 'Yes. Upload the downloaded .pptx file to Google Drive and open it directly in Google Slides.'),
            ('Is there a page limit for PDF to PPT conversion?', 'To keep conversions fast, PDFs up to 150 pages are supported per file.'),
        ],
        'related': [('/ppt-to-pdf', 'PPT to PDF'), ('/pdf-to-jpg', 'PDF to JPG'), ('/pdf-to-word', 'PDF to Word'), ('/split', 'Split PDF')],
    },
    '/ppt-to-pdf': {
        'name': 'PPT to PDF',
        'title': 'PPT to PDF Converter Online Free - PowerPoint PPTX to PDF | DocBind',
        'description': 'Convert PowerPoint presentations (PPT, PPTX) to PDF online for free. Lock slide layouts and fonts so decks look sharp on any device.',
        'keywords': 'ppt to pdf, pptx to pdf converter online free, convert powerpoint to pdf, slides to pdf free, save ppt as pdf online',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more PowerPoint (.ppt or .pptx) files.',
            'Check your queued files and click Add more files if needed.',
            'Click Convert to PDF to convert every slide cleanly.',
            'Download your ready-to-share PDF deck immediately.',
        ],
        'features': [
            ('PPT & PPTX Supported', 'Works with both modern .pptx and older .ppt PowerPoint decks.'),
            ('Shareable Format', 'Lock slide layouts before emailing clients, professors, or teams.'),
            ('Automatic Cleanup', 'Source decks and converted PDFs are deleted right after download.'),
        ],
        'faqs': [
            ('Why convert PowerPoint slides to PDF before sharing?', 'PDFs lock fonts and slide positions so your deck looks identical on Windows, Mac, Android, and iOS.'),
            ('Can I convert multiple presentations at once?', 'Yes. Upload several .ppt/.pptx files and download them all as one ZIP archive.'),
            ('Will animations play in the PDF?', 'PDF is a static document format, so each slide renders cleanly in its final visual state.'),
        ],
        'related': [('/pdf-to-ppt', 'PDF to PPT'), ('/word-to-pdf', 'Word to PDF'), ('/merge', 'Merge PDF'), ('/watermark', 'Watermark PDF')],
    },
    '/pdf-to-jpg': {
        'name': 'PDF to JPG',
        'title': 'PDF to JPG Converter Online Free - Convert PDF Pages to Images | DocBind',
        'description': 'Convert every PDF page to high-quality JPG images online for free. Fast 2x resolution rendering with instant ZIP download—no sign-up needed.',
        'keywords': 'pdf to jpg, pdf to jpeg converter online free, convert pdf to image, pdf page to jpg high quality, save pdf as jpg, extract images from pdf pages',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload one or more PDF files you want converted into images.',
            'Review the file list or add extra PDFs.',
            'Click Convert to JPG to render each page as a sharp 2x-resolution JPEG image.',
            'Download your JPG image (or ZIP archive for multi-page documents).',
        ],
        'features': [
            ('High-Resolution JPGs', '2x matrix rendering keeps text, graphs, and diagrams sharp for sharing or printing.'),
            ('Every Page Exported', 'Automatically numbers exported images (filename_page_1.jpg, page_2.jpg, etc.).'),
            ('Bulk ZIP Download', 'Multi-page outputs are neatly zipped for one-click downloading.'),
        ],
        'faqs': [
            ('What quality are the exported JPG images?', 'Pages are rendered at 2x scale so text stays crisp for presentations, WhatsApp, or social media.'),
            ('How are multiple pages delivered?', 'Single-page PDFs download as a direct .jpg file; multi-page PDFs download inside a .zip archive.'),
            ('Can I convert JPG images back to PDF?', 'Yes! Use our free JPG to PDF tool to combine images back into a single PDF.'),
        ],
        'related': [('/jpg-to-pdf', 'JPG to PDF'), ('/pdf-to-ppt', 'PDF to PPT'), ('/split', 'Split PDF'), ('/pdf-to-ocr', 'PDF to OCR')],
    },
    '/jpg-to-pdf': {
        'name': 'JPG to PDF',
        'title': 'JPG to PDF Converter Online Free - Images (PNG, JPG) to PDF | DocBind',
        'description': 'Convert JPG, JPEG, PNG, and TIFF images to a single PDF online for free. Combine photos, notes, and receipts into one clean document in seconds.',
        'keywords': 'jpg to pdf, jpeg to pdf converter online free, png to pdf, image to pdf, convert photo to pdf, combine images into one pdf, tiff to pdf free',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Select or drag one or more JPG, JPEG, PNG, or TIFF images into the upload box.',
            'Review your selected image list and add or remove images as needed.',
            'Click Convert to PDF to combine all images into a single document.',
            'Download your unified PDF file immediately.',
        ],
        'features': [
            ('Multi-Format Support', 'Combine JPG, JPEG, PNG, and TIFF images seamlessly into one PDF.'),
            ('Zero Watermarks', 'Create clean PDFs for forms, assignments, receipts, and portfolios.'),
            ('Instant Processing', 'Transparent PNGs are cleanly converted to RGB so backgrounds render properly.'),
        ],
        'faqs': [
            ('Can I combine multiple photos into a single PDF file?', 'Yes. Select all your photos together and DocBind merges them into one multi-page PDF.'),
            ('Does it support PNG and TIFF as well as JPG?', 'Yes. JPG, JPEG, PNG, and TIFF images are all supported.'),
            ('Are there any watermarks or page limits added?', 'No watermarks are ever added; total upload size is up to 16 MB per request.'),
        ],
        'related': [('/pdf-to-jpg', 'PDF to JPG'), ('/ocr-to-pdf', 'OCR to PDF'), ('/add-pages', 'Add Pages'), ('/merge', 'Merge PDF')],
    },
    '/pdf-to-ocr': {
        'name': 'PDF to OCR',
        'title': 'PDF to OCR Online Free - Extract Text from Scanned PDF | DocBind',
        'description': 'Extract editable text from scanned PDF files online for free using browser-based OCR (Tesseract). Private—your files never leave your device.',
        'keywords': 'pdf to ocr, extract text from scanned pdf online free, ocr pdf converter, scanned pdf to text, pdf text extractor, image pdf to text browser',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload a scanned or image-based PDF file.',
            'Click Extract Text to launch the built-in browser OCR engine.',
            'Watch the live page-by-page progress bar as text is recognized.',
            'Copy the extracted text or click Download .txt to save it locally.',
        ],
        'features': [
            ('100% Browser-Side Privacy', 'Powered by Tesseract.js and PDF.js—your scanned PDF is never uploaded to any server.'),
            ('2x Render Accuracy', 'Each page is upscaled before OCR for cleaner character recognition.'),
            ('Copy or Download TXT', 'Review text directly in the editor box, copy with one click, or save as .txt.'),
        ],
        'faqs': [
            ('Are my scanned PDFs uploaded to your server?', 'No! PDF to OCR runs completely inside your web browser for maximum privacy.'),
            ('Why does OCR take a few seconds on the first run?', 'Your browser downloads the lightweight OCR language data once, then processes every page locally.'),
            ('How can I improve OCR accuracy?', 'Clear, high-contrast scans with straight text produce the most accurate extracted output.'),
        ],
        'related': [('/ocr-to-pdf', 'OCR to PDF'), ('/pdf-to-word', 'PDF to Word'), ('/pdf-to-jpg', 'PDF to JPG'), ('/split', 'Split PDF')],
    },
    '/ocr-to-pdf': {
        'name': 'OCR Image to PDF',
        'title': 'OCR Image to PDF Online Free - Convert Scanned Image to PDF | DocBind',
        'description': 'Run OCR on JPG or PNG images directly in your browser and generate a clean, selectable text PDF for free. Private client-side processing.',
        'keywords': 'ocr image to pdf, image to searchable pdf online free, jpg to text pdf, scanned photo to pdf ocr, png ocr to pdf, browser ocr pdf generator',
        'category': 'UtilitiesApplication',
        'how_to': [
            'Upload a scanned JPG or PNG image containing printed text.',
            'Preview your image to make sure the text is clear and upright.',
            'Click Generate Secure PDF to recognize text directly in your browser.',
            'Your clean, selectable text PDF downloads automatically when finished.',
        ],
        'features': [
            ('On-Device OCR', 'Runs locally using Tesseract.js and jsPDF so sensitive scans stay private.'),
            ('Automatic Wrapping', 'Recognized text is cleanly wrapped and paginated across PDF pages.'),
            ('No Sign-Up Needed', 'Convert screenshots, notes, and printed pages instantly with zero watermarks.'),
        ],
        'faqs': [
            ('Does OCR Image to PDF upload my photo to a server?', 'No. All text recognition and PDF generation happen directly inside your browser.'),
            ('Which image formats work best?', 'Upload sharp PNG or JPG images with clear printed English text for the best results.'),
            ('What if I just want plain text instead of a PDF?', 'Use our PDF to OCR tool for PDFs or copy text from scanned documents directly.'),
        ],
        'related': [('/pdf-to-ocr', 'PDF to OCR'), ('/jpg-to-pdf', 'JPG to PDF'), ('/pdf-to-word', 'PDF to Word'), ('/protect-pdf', 'Protect PDF')],
    },
}


def get_seo_for_path(path):
    """Return structured SEO metadata dict for the given request path."""
    if path == '/':
        return HOME_SEO
    if path in TOOLS_SEO:
        return TOOLS_SEO[path]
    if path in STATIC_PAGE_SEO:
        return STATIC_PAGE_SEO[path]
    return HOME_SEO
