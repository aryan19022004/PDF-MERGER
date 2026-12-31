(function () {
    if (typeof jsQR === 'undefined') return;

    const tabUpload = document.getElementById('qr-tab-upload');
    const tabCamera = document.getElementById('qr-tab-camera');
    const uploadPanel = document.getElementById('qr-reader-upload-panel');
    const cameraPanel = document.getElementById('qr-reader-camera-panel');
    const dropzone = document.getElementById('qr-reader-dropzone');
    const fileInput = document.getElementById('qr-reader-file');
    const previewWrap = document.getElementById('qr-reader-preview-wrap');
    const previewImg = document.getElementById('qr-reader-preview-img');
    const fileLabel = document.getElementById('qr-reader-file-label');
    const resetBtn = document.getElementById('qr-reader-reset-btn');

    const videoEl = document.getElementById('qr-camera-video');
    const camStatus = document.getElementById('qr-camera-status');
    const camStopBtn = document.getElementById('qr-camera-stop-btn');

    const resultHeader = document.getElementById('qr-result-header');
    const resultIconWrap = document.getElementById('qr-result-icon-wrap');
    const resultIcon = document.getElementById('qr-result-icon');
    const resultBadge = document.getElementById('qr-result-type-badge');
    const resultEmpty = document.getElementById('qr-result-empty');
    const resultError = document.getElementById('qr-result-error');
    const resultErrorMsg = document.getElementById('qr-result-error-msg');
    const resultContent = document.getElementById('qr-result-content');
    const parsedFields = document.getElementById('qr-parsed-fields');
    const parsedActions = document.getElementById('qr-parsed-actions');
    const rawTextEl = document.getElementById('qr-raw-text');
    const copyRawBtn = document.getElementById('qr-copy-raw-btn');
    const workCanvas = document.getElementById('qr-work-canvas');
    const workCtx = workCanvas.getContext('2d', { willReadFrequently: true });

    let stream = null;
    let rafId = null;
    let currentRaw = '';

    function isSafeHref(url) {
        try {
            const p = new URL(url);
            return ['http:', 'https:', 'mailto:', 'tel:', 'sms:', 'upi:'].includes(p.protocol);
        } catch { return false; }
    }

    function copyText(text, label = 'Copied!') {
        if (!navigator.clipboard) return showToast('Clipboard unavailable.', 'error');
        navigator.clipboard.writeText(text).then(
            () => showToast(label, 'success'),
            () => showToast('Copy failed.', 'error')
        );
    }

    const unescapeWifi = str => String(str || '').replace(/\\([\\;,:"])/g, '$1');

    function parseQrData(raw) {
        const s = String(raw || '').trim();

        // UPI Payment
        if (/^upi:\/\/pay/i.test(s)) {
            try {
                const u = new URL(s);
                const pa = u.searchParams.get('pa') || '';
                const pn = u.searchParams.get('pn') || '';
                const am = u.searchParams.get('am') || '';
                const tn = u.searchParams.get('tn') || '';
                const fields = [{ label: 'UPI ID', value: pa, copy: true, primary: true }];
                if (pn) fields.push({ label: 'Payee Name', value: pn });
                if (am) fields.push({ label: 'Amount', value: `₹ ${am}`, primary: true });
                if (tn) fields.push({ label: 'Note', value: tn });
                const actions = [{ label: 'Copy UPI ID', icon: 'fa-regular fa-copy', style: 'primary', onClick: () => copyText(pa, 'UPI ID copied!') }];
                if (isSafeHref(s)) actions.push({ label: 'Open UPI App', icon: 'fa-solid fa-indian-rupee-sign', style: 'secondary', href: s });
                return {
                    type: 'UPI Payment',
                    icon: 'fa-solid fa-indian-rupee-sign',
                    headerClass: 'bg-indigo-50 border-indigo-100 text-indigo-900',
                    iconColor: 'text-indigo-600',
                    fields,
                    actions,
                };
            } catch { /* fall through */ }
        }

        // Wi-Fi
        if (/^WIFI:/i.test(s)) {
            const get = k => {
                const m = s.match(new RegExp(`(?:^|;)${k}:((?:\\\\.|[^;])*)`, 'i'));
                return m ? unescapeWifi(m[1]) : '';
            };
            const ssid = get('S'), pass = get('P'), enc = get('T') || 'Open', hidden = get('H') === 'true' ? 'Yes' : 'No';
            const fields = [
                { label: 'Network (SSID)', value: ssid || '(Unknown)', copy: Boolean(ssid), primary: true },
                { label: 'Password', value: pass || '(Open — no password)', copy: Boolean(pass), primary: Boolean(pass) },
                { label: 'Security', value: `${enc}${hidden === 'Yes' ? ' • Hidden' : ''}` },
            ];
            const actions = [];
            if (pass) actions.push({ label: 'Copy Password', icon: 'fa-regular fa-copy', style: 'primary', onClick: () => copyText(pass, 'Wi-Fi password copied!') });
            if (ssid) actions.push({ label: 'Copy SSID', icon: 'fa-solid fa-wifi', style: 'secondary', onClick: () => copyText(ssid, 'SSID copied!') });
            return {
                type: 'Wi-Fi Network',
                icon: 'fa-solid fa-wifi',
                headerClass: 'bg-sky-50 border-sky-100 text-sky-900',
                iconColor: 'text-sky-600',
                fields,
                actions,
            };
        }

        // vCard Contact
        if (/^BEGIN:VCARD/i.test(s)) {
            const find = p => {
                const m = s.match(new RegExp(`^${p}(?:;[^:]*)?:(.*)$`, 'im'));
                return m ? m[1].trim() : '';
            };
            const name = find('FN') || find('N').replace(/;/g, ' ').trim();
            const phone = find('TEL'), email = find('EMAIL'), org = find('ORG'), url = find('URL');
            const fields = [];
            if (name) fields.push({ label: 'Contact Name', value: name, primary: true, copy: true });
            if (phone) fields.push({ label: 'Phone', value: phone, copy: true });
            if (email) fields.push({ label: 'Email', value: email, copy: true });
            if (org) fields.push({ label: 'Company', value: org });
            if (url) fields.push({ label: 'Website', value: url, copy: true });
            const actions = [{
                label: 'Save Contact (.vcf)',
                icon: 'fa-solid fa-download',
                style: 'primary',
                onClick: () => {
                    const blob = new Blob([s], { type: 'text/vcard;charset=utf-8' });
                    const a = document.createElement('a');
                    a.href = URL.createObjectURL(blob);
                    a.download = `${(name || 'contact').replace(/[^\w-]+/g, '_')}.vcf`;
                    a.click();
                    URL.revokeObjectURL(a.href);
                    showToast('Contact (.vcf) saved!', 'success');
                },
            }];
            if (phone) actions.push({ label: 'Call', icon: 'fa-solid fa-phone', style: 'secondary', href: `tel:${phone}` });
            return {
                type: 'vCard Contact',
                icon: 'fa-regular fa-address-card',
                headerClass: 'bg-violet-50 border-violet-100 text-violet-900',
                iconColor: 'text-violet-600',
                fields,
                actions,
            };
        }

        // WhatsApp
        if (/^https?:\/\/(wa\.me|api\.whatsapp\.com\/send)/i.test(s)) {
            try {
                const u = new URL(s);
                const num = u.hostname === 'wa.me'
                    ? u.pathname.replace(/\D/g, '')
                    : (u.searchParams.get('phone') || '').replace(/\D/g, '');
                const msg = u.searchParams.get('text') || '';
                const fields = [];
                if (num) fields.push({ label: 'WhatsApp Number', value: `+${num}`, copy: true, primary: true });
                if (msg) fields.push({ label: 'Message', value: msg, copy: true });
                const actions = [{ label: 'Open WhatsApp', icon: 'fa-brands fa-whatsapp', style: 'emerald', href: s, external: true }];
                if (num) actions.push({ label: 'Copy Number', icon: 'fa-regular fa-copy', style: 'secondary', onClick: () => copyText(`+${num}`, 'Number copied!') });
                return {
                    type: 'WhatsApp Chat',
                    icon: 'fa-brands fa-whatsapp',
                    headerClass: 'bg-emerald-50 border-emerald-100 text-emerald-900',
                    iconColor: 'text-emerald-600',
                    fields,
                    actions,
                };
            } catch { /* fall through */ }
        }

        // Email
        if (/^mailto:/i.test(s)) {
            try {
                const u = new URL(s);
                const to = decodeURIComponent(u.pathname);
                const sub = u.searchParams.get('subject') || '';
                const body = u.searchParams.get('body') || '';
                const fields = [{ label: 'Email', value: to, copy: true, primary: true }];
                if (sub) fields.push({ label: 'Subject', value: sub, copy: true });
                if (body) fields.push({ label: 'Message', value: body, copy: true });
                return {
                    type: 'Email',
                    icon: 'fa-regular fa-envelope',
                    headerClass: 'bg-blue-50 border-blue-100 text-blue-900',
                    iconColor: 'text-blue-600',
                    fields,
                    actions: [
                        { label: 'Send Email', icon: 'fa-regular fa-paper-plane', style: 'primary', href: s },
                        { label: 'Copy', icon: 'fa-regular fa-copy', style: 'secondary', onClick: () => copyText(to, 'Email copied!') },
                    ],
                };
            } catch { /* fall through */ }
        }

        // Phone
        if (/^tel:/i.test(s)) {
            const num = s.replace(/^tel:/i, '').trim();
            return {
                type: 'Phone Number',
                icon: 'fa-solid fa-phone',
                headerClass: 'bg-teal-50 border-teal-100 text-teal-900',
                iconColor: 'text-teal-600',
                fields: [{ label: 'Number', value: num, copy: true, primary: true }],
                actions: [
                    { label: 'Call Now', icon: 'fa-solid fa-phone', style: 'primary', href: s },
                    { label: 'Copy', icon: 'fa-regular fa-copy', style: 'secondary', onClick: () => copyText(num, 'Number copied!') },
                ],
            };
        }

        // SMS
        if (/^(smsto|sms):/i.test(s)) {
            const rest = s.replace(/^(smsto|sms):/i, '');
            const idx = rest.indexOf(':');
            const num = idx >= 0 ? rest.slice(0, idx) : rest;
            const msg = idx >= 0 ? rest.slice(idx + 1) : '';
            const fields = [{ label: 'Phone Number', value: num, copy: true, primary: true }];
            if (msg) fields.push({ label: 'SMS Text', value: msg, copy: true });
            return {
                type: 'SMS Message',
                icon: 'fa-regular fa-comment-dots',
                headerClass: 'bg-amber-50 border-amber-100 text-amber-900',
                iconColor: 'text-amber-600',
                fields,
                actions: [{ label: 'Copy Text', icon: 'fa-regular fa-copy', style: 'primary', onClick: () => copyText(msg || num, 'Copied!') }],
            };
        }

        // URLs (with platform branding)
        if (/^https?:\/\//i.test(s)) {
            let meta = {
                type: 'Website Link', icon: 'fa-solid fa-link',
                headerClass: 'bg-indigo-50 border-indigo-100 text-indigo-900', iconColor: 'text-primary', openLabel: 'Open Link',
            };
            if (/instagram\.com/i.test(s)) {
                meta = { type: 'Instagram', icon: 'fa-brands fa-instagram', headerClass: 'bg-pink-50 border-pink-100 text-pink-900', iconColor: 'text-pink-600', openLabel: 'Open Instagram' };
            } else if (/youtube\.com|youtu\.be/i.test(s)) {
                meta = { type: 'YouTube', icon: 'fa-brands fa-youtube', headerClass: 'bg-red-50 border-red-100 text-red-900', iconColor: 'text-red-600', openLabel: 'Open YouTube' };
            } else if (/forms\.gle|docs\.google\.com\/forms/i.test(s)) {
                meta = { type: 'Google Form', icon: 'fa-regular fa-rectangle-list', headerClass: 'bg-violet-50 border-violet-100 text-violet-900', iconColor: 'text-violet-600', openLabel: 'Open Form' };
            } else if (/maps\.google\.|goo\.gl\/maps|google\.com\/maps/i.test(s)) {
                meta = { type: 'Map Location', icon: 'fa-solid fa-location-dot', headerClass: 'bg-orange-50 border-orange-100 text-orange-900', iconColor: 'text-orange-600', openLabel: 'Open in Maps' };
            }
            const actions = [];
            if (isSafeHref(s)) actions.push({ label: meta.openLabel, icon: 'fa-solid fa-arrow-up-right-from-square', style: 'primary', href: s, external: true });
            actions.push({ label: 'Copy Link', icon: 'fa-regular fa-copy', style: 'secondary', onClick: () => copyText(s, 'Link copied!') });
            return {
                ...meta,
                fields: [{ label: 'URL', value: s, copy: true, primary: true }],
                actions,
            };
        }

        // Plain Text
        return {
            type: 'Plain Text',
            icon: 'fa-solid fa-align-left',
            headerClass: 'bg-slate-100 border-slate-200 text-slate-900',
            iconColor: 'text-slate-600',
            fields: [{ label: 'Text', value: s, copy: true, primary: true }],
            actions: [{ label: 'Copy Text', icon: 'fa-regular fa-copy', style: 'primary', onClick: () => copyText(s, 'Text copied!') }],
        };
    }

    function renderResult(raw) {
        currentRaw = raw;
        const p = parseQrData(raw);
        resultEmpty.classList.add('hidden');
        resultError.classList.add('hidden');
        resultContent.classList.remove('hidden');

        resultHeader.className = `px-5 py-4 flex items-center justify-between gap-3 border-b ${p.headerClass}`;
        resultIcon.className = `${p.icon} ${p.iconColor}`;
        resultBadge.textContent = p.type;

        parsedFields.innerHTML = '';
        p.fields.forEach(f => {
            const row = document.createElement('div');
            row.className = f.primary
                ? 'rounded-xl bg-slate-50 border border-slate-200/80 p-3.5'
                : 'rounded-xl bg-white border border-slate-100 px-3.5 py-2.5';

            const head = document.createElement('div');
            head.className = 'flex items-center justify-between gap-2 mb-0.5';
            const lbl = document.createElement('span');
            lbl.className = 'text-[10px] font-bold uppercase tracking-wider text-slate-400';
            lbl.textContent = f.label;
            head.appendChild(lbl);

            if (f.copy) {
                const c = document.createElement('button');
                c.type = 'button';
                c.className = 'text-[11px] font-bold text-primary hover:underline cursor-pointer';
                c.textContent = 'Copy';
                c.addEventListener('click', () => copyText(f.value, `${f.label} copied!`));
                head.appendChild(c);
            }
            row.appendChild(head);

            const v = document.createElement('p');
            v.className = f.primary
                ? 'text-[15px] font-bold text-slate-900 break-all whitespace-pre-wrap'
                : 'text-sm font-medium text-slate-700 break-all whitespace-pre-wrap';
            v.textContent = f.value;
            row.appendChild(v);
            parsedFields.appendChild(row);
        });

        parsedActions.innerHTML = '';
        const styles = {
            primary: 'bg-gradient-to-r from-primary to-secondary text-white shadow-sm hover:opacity-95',
            emerald: 'bg-emerald-600 hover:bg-emerald-700 text-white shadow-sm',
            secondary: 'bg-slate-100 hover:bg-slate-200 text-slate-700',
        };
        p.actions.forEach(a => {
            const cls = `flex-1 min-w-[130px] justify-center px-4 py-2.5 rounded-xl font-bold text-xs transition-all inline-flex items-center gap-2 cursor-pointer ${styles[a.style] || styles.secondary}`;
            if (a.href && isSafeHref(a.href)) {
                const el = document.createElement('a');
                el.href = a.href;
                el.className = cls;
                if (a.external) { el.target = '_blank'; el.rel = 'noopener noreferrer'; }
                const ic = document.createElement('i'); ic.className = a.icon;
                el.appendChild(ic); el.appendChild(document.createTextNode(' ' + a.label));
                parsedActions.appendChild(el);
            } else {
                const el = document.createElement('button');
                el.type = 'button'; el.className = cls;
                const ic = document.createElement('i'); ic.className = a.icon;
                el.appendChild(ic); el.appendChild(document.createTextNode(' ' + a.label));
                if (a.onClick) el.addEventListener('click', a.onClick);
                parsedActions.appendChild(el);
            }
        });

        rawTextEl.textContent = raw;
        showToast(`${p.type} detected!`, 'success');
    }

    function showError(msg) {
        resultEmpty.classList.add('hidden');
        resultContent.classList.add('hidden');
        resultError.classList.remove('hidden');
        resultErrorMsg.textContent = msg;
        showToast('No QR code detected.', 'error');
    }

    function resetState() {
        previewWrap.classList.add('hidden');
        dropzone.classList.remove('hidden');
        previewImg.src = '';
        fileLabel.textContent = '';
        resultContent.classList.add('hidden');
        resultError.classList.add('hidden');
        resultEmpty.classList.remove('hidden');
        currentRaw = '';
    }

    function tryDecodeCanvas(src, maxDims = [1200, 720, 2000]) {
        const sw = src.naturalWidth || src.width, sh = src.naturalHeight || src.height;
        if (!sw || !sh) return null;
        for (const maxDim of maxDims) {
            const scale = Math.min(1, maxDim / Math.max(sw, sh));
            const dw = Math.max(1, Math.round(sw * scale)), dh = Math.max(1, Math.round(sh * scale));
            workCanvas.width = dw; workCanvas.height = dh;
            workCtx.fillStyle = '#ffffff';
            workCtx.fillRect(0, 0, dw, dh);
            workCtx.drawImage(src, 0, 0, dw, dh);
            const hit = jsQR(workCtx.getImageData(0, 0, dw, dh).data, dw, dh, { inversionAttempts: 'attemptBoth' });
            if (hit && hit.data) return hit.data;
        }
        return null;
    }

    async function handlePdfFile(file) {
        if (!window.pdfjsLib) return showError('PDF reader failed to load. Upload a screenshot instead.');
        try {
            const pdf = await pdfjsLib.getDocument({ data: await file.arrayBuffer() }).promise;
            const maxPages = Math.min(pdf.numPages, 5);
            let firstThumb = '';
            for (let p = 1; p <= maxPages; p++) {
                const page = await pdf.getPage(p);
                const vp = page.getViewport({ scale: 2.2 });
                const c = document.createElement('canvas');
                c.width = vp.width; c.height = vp.height;
                await page.render({ canvasContext: c.getContext('2d', { willReadFrequently: true }), viewport: vp }).promise;
                if (p === 1) firstThumb = c.toDataURL('image/png');
                const found = tryDecodeCanvas(c, [1800, 1100]);
                if (found) {
                    previewImg.src = c.toDataURL('image/png');
                    fileLabel.textContent = `${file.name} • Page ${p}`;
                    previewWrap.classList.remove('hidden');
                    dropzone.classList.add('hidden');
                    return renderResult(found);
                }
            }
            if (firstThumb) {
                previewImg.src = firstThumb; fileLabel.textContent = file.name;
                previewWrap.classList.remove('hidden'); dropzone.classList.add('hidden');
            }
            showError(`Scanned ${maxPages} page(s) but found no clear QR code.`);
        } catch {
            showError('Could not read PDF. Ensure it is not password-protected.');
        }
    }

    function handleImageFile(file) {
        const reader = new FileReader();
        reader.onload = ev => {
            const img = new Image();
            img.onload = () => {
                previewImg.src = ev.target.result;
                fileLabel.textContent = file.name || 'Pasted screenshot';
                previewWrap.classList.remove('hidden');
                dropzone.classList.add('hidden');
                const decoded = tryDecodeCanvas(img);
                if (decoded) renderResult(decoded);
                else showError('No QR detected. Crop closer to the QR and retry.');
            };
            img.onerror = () => showError('Invalid image file.');
            img.src = ev.target.result;
        };
        reader.readAsDataURL(file);
    }

    function handleFile(file) {
        if (!file) return;
        const isPdf = file.type === 'application/pdf' || /\.pdf$/i.test(file.name || '');
        if (isPdf) handlePdfFile(file);
        else if (file.type.startsWith('image/') || /\.(png|jpe?g|webp|gif|bmp)$/i.test(file.name || '')) handleImageFile(file);
        else showToast('Please upload an image or PDF.', 'error');
    }

    fileInput.addEventListener('change', e => {
        if (e.target.files?.[0]) handleFile(e.target.files[0]);
        fileInput.value = '';
    });
    ['dragover', 'dragenter'].forEach(ev => dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.add('qr-drop-active'); }));
    ['dragleave', 'drop'].forEach(ev => dropzone.addEventListener(ev, e => { e.preventDefault(); dropzone.classList.remove('qr-drop-active'); }));
    dropzone.addEventListener('drop', e => { if (e.dataTransfer?.files?.[0]) handleFile(e.dataTransfer.files[0]); });

    document.addEventListener('paste', e => {
        const items = e.clipboardData?.items;
        if (!items) return;
        for (const item of items) {
            if (item.type.startsWith('image/')) {
                const f = item.getAsFile();
                if (f) { switchMode('upload'); handleImageFile(f); break; }
            }
        }
    });

    resetBtn.addEventListener('click', resetState);
    if (copyRawBtn) copyRawBtn.addEventListener('click', () => { if (currentRaw) copyText(currentRaw, 'Raw data copied!'); });

    function stopCamera() {
        if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
        if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
        videoEl.srcObject = null;
    }
    function scanLoop() {
        if (!stream) return;
        if (videoEl.readyState === videoEl.HAVE_ENOUGH_DATA && videoEl.videoWidth) {
            workCanvas.width = videoEl.videoWidth; workCanvas.height = videoEl.videoHeight;
            workCtx.drawImage(videoEl, 0, 0);
            const hit = jsQR(workCtx.getImageData(0, 0, workCanvas.width, workCanvas.height).data, workCanvas.width, workCanvas.height, { inversionAttempts: 'dontInvert' });
            if (hit && hit.data) {
                stopCamera();
                renderResult(hit.data);
                switchMode('upload', false);
                return;
            }
        }
        rafId = requestAnimationFrame(scanLoop);
    }
    async function startCamera() {
        if (!navigator.mediaDevices?.getUserMedia) {
            camStatus.textContent = 'Camera unavailable. Use Upload instead.';
            return;
        }
        try {
            camStatus.textContent = 'Point camera at QR code...';
            stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
            videoEl.srcObject = stream;
            await videoEl.play();
            scanLoop();
        } catch {
            camStatus.textContent = 'Camera denied. Upload an image instead.';
        }
    }
    function switchMode(mode, autoStart = true) {
        const isCam = mode === 'camera';
        tabUpload.classList.toggle('active', !isCam);
        tabCamera.classList.toggle('active', isCam);
        uploadPanel.classList.toggle('hidden', isCam);
        cameraPanel.classList.toggle('hidden', !isCam);
        if (isCam && autoStart) startCamera();
        else stopCamera();
    }
    tabUpload.addEventListener('click', () => switchMode('upload'));
    tabCamera.addEventListener('click', () => switchMode('camera'));
    camStopBtn.addEventListener('click', () => { stopCamera(); switchMode('upload'); });
    window.addEventListener('beforeunload', stopCamera);
})();
