(function () {
    const appEl = document.getElementById('qr-app');
    if (!appEl || typeof QRCodeStyling === 'undefined') return;

    const TYPE_LABELS = {
        url: 'URL / Link',
        image: 'Image',
        text: 'Text',
        pdf: 'PDF',
        map: 'Map / Location',
        whatsapp: 'WhatsApp',
        instagram: 'Instagram',
        youtube: 'YouTube',
        google_form: 'Google Forms',
        upi: 'UPI Payment',
        wifi: 'Wi-Fi',
        email: 'Email',
        phone: 'Phone Call',
        sms: 'SMS',
        vcard: 'vCard Contact',
    };

    const LOGO_SVGS = {
        whatsapp: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#25D366"/><path fill="#fff" d="M32 14c-9.9 0-18 8-18 17.8 0 3.1.8 6.2 2.4 8.9L14 50l9.6-2.5c2.6 1.4 5.5 2.1 8.4 2.1 9.9 0 18-8 18-17.8S41.9 14 32 14zm10.5 25.1c-.4 1.2-2.2 2.3-3.5 2.4-.9.1-2.1.2-6.1-1.4-5.1-2.1-8.4-7.3-8.6-7.6-.3-.3-2.1-2.8-2.1-5.3s1.3-3.8 1.8-4.3c.5-.5 1-.7 1.4-.7h1c.3 0 .8-.1 1.2.9.5 1.1 1.5 3.7 1.6 4 .1.3.2.6 0 1-.2.4-.3.6-.6 1-.3.3-.6.8-.9 1-.3.3-.6.6-.3 1.2.3.6 1.5 2.5 3.3 4 2.2 2 4.1 2.6 4.7 2.9.6.3.9.2 1.3-.2.3-.4 1.5-1.7 1.9-2.3.4-.6.8-.5 1.3-.3.5.2 3.4 1.6 4 1.9.6.3 1 .4 1.1.7.2.3.2 1.5-.3 2.7z"/></svg>',
        instagram: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="ig" x1="0%" y1="100%" x2="100%" y2="0%"><stop offset="0%" stop-color="#feda75"/><stop offset="35%" stop-color="#d62976"/><stop offset="100%" stop-color="#4f5bd5"/></linearGradient></defs><rect x="2" y="2" width="60" height="60" rx="16" fill="url(#ig)"/><rect x="14" y="14" width="36" height="36" rx="11" fill="none" stroke="#fff" stroke-width="4"/><circle cx="32" cy="32" r="8.5" fill="none" stroke="#fff" stroke-width="4"/><circle cx="43.5" cy="20.5" r="2.6" fill="#fff"/></svg>',
        youtube: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="2" y="11" width="60" height="42" rx="12" fill="#FF0000"/><polygon points="26,22 26,42 44,32" fill="#fff"/></svg>',
        wifi: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#0284c7"/><path fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" d="M16 26c9-8.5 23-8.5 32 0M22 33.5c5.8-5.5 14.2-5.5 20 0M27.5 40.5c2.5-2.3 6.5-2.3 9 0"/><circle cx="32" cy="46.5" r="3" fill="#fff"/></svg>',
        upi: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#4f46e5"/><text x="32" y="42" font-family="Arial,sans-serif" font-size="30" font-weight="bold" text-anchor="middle" fill="#fff">&#8377;</text></svg>',
        map: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#f97316"/><path fill="#fff" d="M32 14c-8.3 0-15 6.5-15 14.6C17 39.2 32 51 32 51s15-11.8 15-22.4C47 20.5 40.3 14 32 14zm0 20c-3 0-5.5-2.5-5.5-5.5S29 23 32 23s5.5 2.5 5.5 5.5S35 34 32 34z"/></svg>',
    };

    // 9 Curated Templates (8 Full Illustrated Poster Cards + Classic Minimal!)
    const TEMPLATES = [
        {
            id: 'classic', name: 'Classic Clean', cat: 'business', poster: null,
            fg: '#0f172a', fg2: '#0f172a', bg: '#ffffff', dotStyle: 'square', cornerStyle: 'square', logo: 'none',
            heading: '', subtitle: '', footer: '',
            swatch1: '#f8fafc', swatch2: '#e2e8f0', border: '#cbd5e1', icon: 'fa-solid fa-qrcode', iconColor: '#0f172a',
        },
        {
            id: 'love_envelope', name: 'Romantic Love', cat: 'love', poster: 'love_envelope',
            fg: '#7d1725', fg2: '#7d1725', bg: '#fffdf8', dotStyle: 'rounded', cornerStyle: 'extra-rounded', logo: 'none',
            heading: 'For You My Cutie', subtitle: 'With all my heart', footer: 'Scan to open\na little surprise',
            swatch1: '#e7ddd0', swatch2: '#738d7f', border: '#8c2330', icon: 'fa-solid fa-heart', iconColor: '#8c2330',
        },
        {
            id: 'pastel_polaroid', name: 'Cute Pastel', cat: 'love', poster: 'pastel_polaroid',
            fg: '#9333ea', fg2: '#ec4899', bg: '#fdf4ff', dotStyle: 'dots', cornerStyle: 'dot', logo: 'none',
            heading: 'Just For You', subtitle: 'Sweetest vibes only', footer: 'Scan & smile!',
            swatch1: '#fce7f3', swatch2: '#e9d5ff', border: '#d8b4fe', icon: 'fa-regular fa-heart', iconColor: '#a855f7',
        },
        {
            id: 'royal_wedding', name: 'Royal Wedding', cat: 'love', poster: 'royal_wedding',
            fg: '#6b1627', fg2: '#b45309', bg: '#fffbf0', dotStyle: 'classy-rounded', cornerStyle: 'extra-rounded', logo: 'none',
            heading: 'Save The Date', subtitle: "You're warmly invited", footer: 'Scan for wedding details',
            swatch1: '#4a0e1b', swatch2: '#7f1d1d', border: '#d4a34a', icon: 'fa-solid fa-crown', iconColor: '#fcd34d',
        },
        {
            id: 'diwali_glow', name: 'Diwali Glow', cat: 'festival', poster: 'diwali_glow',
            fg: '#b45309', fg2: '#ea580c', bg: '#ffffff', dotStyle: 'rounded', cornerStyle: 'extra-rounded', logo: 'none',
            heading: 'Shubh Diwali', subtitle: 'May light fill your life', footer: 'Scan for festive wishes',
            swatch1: '#2e1065', swatch2: '#9a3412', border: '#f59e0b', icon: 'fa-solid fa-fire-flame-curved', iconColor: '#fde047',
        },
        {
            id: 'holi_splash', name: 'Holi Splash', cat: 'festival', poster: 'holi_splash',
            fg: '#db2777', fg2: '#7c3aed', bg: '#ffffff', dotStyle: 'dots', cornerStyle: 'dot', logo: 'none',
            heading: 'Happy Holi', subtitle: 'Colors of joy & happiness', footer: 'Scan for a colorful surprise',
            swatch1: '#fce7f3', swatch2: '#cffafe', border: '#f472b6', icon: 'fa-solid fa-droplet', iconColor: '#db2777',
        },
        {
            id: 'eid_mubarak', name: 'Eid Mubarak', cat: 'festival', poster: 'eid_mubarak',
            fg: '#047857', fg2: '#0f766e', bg: '#f0fdf9', dotStyle: 'classy-rounded', cornerStyle: 'extra-rounded', logo: 'none',
            heading: 'Eid Mubarak', subtitle: 'Peace, joy & blessings', footer: 'Scan for greetings',
            swatch1: '#022c22', swatch2: '#065f46', border: '#10b981', icon: 'fa-solid fa-moon', iconColor: '#fde68a',
        },
        {
            id: 'birthday_pop', name: 'Birthday Pop', cat: 'event', poster: 'birthday_pop',
            fg: '#6d28d9', fg2: '#d97706', bg: '#faf5ff', dotStyle: 'dots', cornerStyle: 'dot', logo: 'none',
            heading: 'Happy Birthday', subtitle: 'Make a wish today!', footer: 'Scan your birthday gift',
            swatch1: '#f3e8ff', swatch2: '#fef3c7', border: '#c084fc', icon: 'fa-solid fa-cake-candles', iconColor: '#7c3aed',
        },
        {
            id: 'cafe_standee', name: 'Cafe Menu', cat: 'business', poster: 'cafe_standee',
            fg: '#5c2d16', fg2: '#92400e', bg: '#ffffff', dotStyle: 'rounded', cornerStyle: 'extra-rounded', logo: 'none',
            heading: 'Scan For Menu', subtitle: 'Freshly brewed daily', footer: 'ORDER  •  PAY  •  REVIEW',
            swatch1: '#2c1810', swatch2: '#78350f', border: '#d4a34a', icon: 'fa-solid fa-mug-hot', iconColor: '#fde68a',
        },
    ];

    const state = {
        type: appEl.dataset.defaultType || 'url',
        fileMode: { image: 'upload', pdf: 'upload' },
        uploadedUrl: { image: '', pdf: '' },
        fg: '#0f172a',
        fg2: '#0f172a',
        bg: '#ffffff',
        dotStyle: 'square',
        cornerStyle: 'square',
        margin: 12,
        ecc: 'Q',
        format: 'png',
        size: 1000,
        logoMode: 'preset',
        logoPreset: 'none',
        logoData: '',
        activeTemplateId: 'classic',
        tplCat: 'all',
        usePoster: false,
        posterKey: null,
        posterHeading: 'For You My Cutie',
        posterSubtitle: 'With all my heart',
        posterFooter: 'Scan to open\na little surprise',
        currentPayload: '',
        isHosted: false,
    };

    const previewEl = document.getElementById('qr-preview-canvas');
    const posterCanvas = document.getElementById('qr-poster-canvas');
    const frameToggle = document.getElementById('qr-frame-toggle');
    const headingInput = document.getElementById('qr-poster-heading');
    const subtitleInput = document.getElementById('qr-poster-subtitle');
    const footerInput = document.getElementById('qr-poster-footer');
    const svgFrameNote = document.getElementById('qr-svg-frame-note');
    const tplGrid = document.getElementById('qr-tpl-grid');

    const emptyHint = document.getElementById('qr-empty-hint');
    const statusBadge = document.getElementById('qr-live-status');
    const downloadBtn = document.getElementById('qr-download-btn');
    const copyImgBtn = document.getElementById('qr-copy-img-btn');
    const activeBadge = document.getElementById('qr-active-badge');
    const sizeLabel = document.getElementById('qr-size-label');

    const sidebarEl = document.getElementById('qr-sidebar');
    const sidebarCollapseBtn = document.getElementById('qr-sidebar-collapse-btn');
    const mobileCatToggle = document.getElementById('qr-mobile-cat-toggle');
    const mobileCatChevron = document.getElementById('qr-mobile-cat-chevron');
    const mobileActiveLabel = document.getElementById('qr-mobile-active-label');
    const middleScroll = document.getElementById('qr-middle-scroll');

    const fgPicker = document.getElementById('qr-fg-color');
    const fg2Picker = document.getElementById('qr-fg2-color');
    const bgPicker = document.getElementById('qr-bg-color');

    const qr = new QRCodeStyling({
        width: 224,
        height: 224,
        type: 'canvas',
        data: 'https://docbind.in',
        margin: 10,
        qrOptions: { errorCorrectionLevel: 'Q' },
        dotsOptions: { color: '#0f172a', type: 'square' },
        backgroundOptions: { color: '#ffffff' },
        cornersSquareOptions: { color: '#0f172a', type: 'square' },
        cornersDotOptions: { color: '#0f172a', type: 'square' },
        imageOptions: { crossOrigin: 'anonymous', margin: 5, imageSize: 0.34, hideBackgroundDots: true },
    });
    qr.append(previewEl);

    const svgToDataUri = svg => 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    const normalizeUrl = raw => {
        const s = (raw || '').trim();
        return !s ? '' : (/^https?:\/\//i.test(s) ? s : 'https://' + s);
    };
    const escapeWifi = v => String(v || '').replace(/([\\;,:"])/g, '\\$1');
    const val = id => {
        const el = document.getElementById(id);
        return el ? el.value.trim() : '';
    };

    function isPosterActive() {
        return Boolean(state.usePoster && state.posterKey && window.DocBindQRPosters && window.DocBindQRPosters.has(state.posterKey));
    }

    function updatePosterUI() {
        const active = isPosterActive();
        if (frameToggle) frameToggle.checked = active;
        if (headingInput && document.activeElement !== headingInput) headingInput.value = state.posterHeading;
        if (subtitleInput && document.activeElement !== subtitleInput) subtitleInput.value = state.posterSubtitle;
        if (footerInput && document.activeElement !== footerInput) footerInput.value = state.posterFooter.replace(/\n/g, ' ');
        if (svgFrameNote) svgFrameNote.classList.toggle('hidden', !(active && state.format === 'svg'));
    }

    function renderTemplateGrid() {
        if (!tplGrid) return;
        tplGrid.innerHTML = '';
        const list = state.tplCat === 'all' ? TEMPLATES : TEMPLATES.filter(t => t.cat === state.tplCat);
        list.forEach(tpl => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = `qr-tpl-card rounded-2xl border-2 bg-white p-2 text-left cursor-pointer flex flex-col gap-1.5 ${state.activeTemplateId === tpl.id ? 'active' : 'border-slate-100 hover:border-slate-200'}`;

            const swatch = document.createElement('div');
            swatch.className = 'relative h-14 rounded-xl flex items-center justify-center overflow-hidden border';
            swatch.style.background = `linear-gradient(135deg, ${tpl.swatch1}, ${tpl.swatch2})`;
            swatch.style.borderColor = tpl.border;

            const ic = document.createElement('i');
            ic.className = `${tpl.icon} text-xl drop-shadow-sm`;
            ic.style.color = tpl.iconColor;
            swatch.appendChild(ic);

            if (tpl.poster) {
                const pill = document.createElement('span');
                pill.className = 'absolute top-1.5 right-1.5 text-[8px] font-extrabold uppercase px-1.5 py-0.5 rounded-full bg-white/90 text-slate-700 shadow-sm';
                pill.textContent = 'CARD';
                swatch.appendChild(pill);
            }

            btn.appendChild(swatch);

            const nameEl = document.createElement('p');
            nameEl.className = 'text-[11px] font-bold text-slate-800 truncate px-0.5';
            nameEl.textContent = tpl.name;
            btn.appendChild(nameEl);

            const subEl = document.createElement('p');
            subEl.className = 'text-[9px] font-semibold text-slate-400 truncate px-0.5 -mt-1';
            subEl.textContent = tpl.heading || 'Plain QR code';
            btn.appendChild(subEl);

            btn.addEventListener('click', () => applyTemplate(tpl));
            tplGrid.appendChild(btn);
        });
    }

    function applyTemplate(tpl) {
        state.activeTemplateId = tpl.id;
        state.fg = tpl.fg;
        state.fg2 = tpl.fg2;
        state.bg = tpl.bg;
        state.dotStyle = tpl.dotStyle;
        state.cornerStyle = tpl.cornerStyle;
        state.posterKey = tpl.poster;
        state.usePoster = Boolean(tpl.poster);
        state.posterHeading = tpl.heading;
        state.posterSubtitle = tpl.subtitle;
        state.posterFooter = tpl.footer;

        fgPicker.value = tpl.fg;
        fg2Picker.value = tpl.fg2;
        bgPicker.value = tpl.bg;
        document.querySelectorAll('[data-dot-style]').forEach(b => b.classList.toggle('active', b.dataset.dotStyle === tpl.dotStyle));
        document.querySelectorAll('[data-corner-style]').forEach(b => b.classList.toggle('active', b.dataset.cornerStyle === tpl.cornerStyle));

        // Poster cards look cleanest without an extra center logo cluttering the heart/frame
        applyLogoPreset(tpl.logo);
        renderTemplateGrid();
        updatePosterUI();
        renderQR();
        showToast(`${tpl.name} applied!`, 'success');
    }

    function buildPayload() {
        state.isHosted = false;
        switch (state.type) {
            case 'url': return normalizeUrl(val('qr-url-input'));
            case 'whatsapp': {
                const code = val('qr-wa-code').replace(/\D/g, '');
                const num = val('qr-wa-phone').replace(/\D/g, '');
                if (!num) return '';
                const msg = val('qr-wa-msg');
                return `https://wa.me/${code}${num}${msg ? '?text=' + encodeURIComponent(msg) : ''}`;
            }
            case 'instagram': {
                const raw = val('qr-ig-input');
                if (!raw) return '';
                if (/^https?:\/\//i.test(raw) || raw.includes('instagram.com')) return normalizeUrl(raw);
                const handle = raw.replace(/^@+/, '').replace(/\s+/g, '');
                return handle ? `https://instagram.com/${handle}` : '';
            }
            case 'youtube': {
                const raw = val('qr-yt-input');
                if (!raw) return '';
                if (/^https?:\/\//i.test(raw) || raw.includes('youtube.com') || raw.includes('youtu.be')) return normalizeUrl(raw);
                const handle = raw.startsWith('@') ? raw : `@${raw}`;
                return `https://www.youtube.com/${handle.replace(/\s+/g, '')}`;
            }
            case 'text': return val('qr-text-input');
            case 'image':
                if (state.fileMode.image === 'upload') {
                    if (state.uploadedUrl.image) { state.isHosted = true; return state.uploadedUrl.image; }
                    return '';
                }
                return normalizeUrl(val('qr-image-url-input'));
            case 'pdf':
                if (state.fileMode.pdf === 'upload') {
                    if (state.uploadedUrl.pdf) { state.isHosted = true; return state.uploadedUrl.pdf; }
                    return '';
                }
                return normalizeUrl(val('qr-pdf-url-input'));
            case 'map': {
                const link = val('qr-map-link');
                if (link) return normalizeUrl(link);
                const lat = val('qr-map-lat'), lng = val('qr-map-lng');
                return (lat && lng) ? `https://maps.google.com/?q=${encodeURIComponent(lat)},${encodeURIComponent(lng)}` : '';
            }
            case 'google_form': return normalizeUrl(val('qr-form-input'));
            case 'upi': {
                const pa = val('qr-upi-id');
                if (!pa || !pa.includes('@')) return '';
                const params = new URLSearchParams({ pa, cu: 'INR' });
                if (val('qr-upi-name')) params.set('pn', val('qr-upi-name'));
                const am = val('qr-upi-amount');
                if (am && Number(am) > 0) params.set('am', Number(am).toFixed(2));
                if (val('qr-upi-note')) params.set('tn', val('qr-upi-note'));
                return `upi://pay?${params.toString()}`;
            }
            case 'wifi': {
                const ssid = val('qr-wifi-ssid');
                if (!ssid) return '';
                const enc = val('qr-wifi-enc') || 'WPA';
                const pass = enc === 'nopass' ? '' : val('qr-wifi-pass');
                const hidden = document.getElementById('qr-wifi-hidden')?.checked ? 'true' : 'false';
                return `WIFI:T:${enc};S:${escapeWifi(ssid)};P:${escapeWifi(pass)};H:${hidden};;`;
            }
            case 'email': {
                const to = val('qr-email-to');
                if (!to) return '';
                const p = new URLSearchParams();
                if (val('qr-email-sub')) p.set('subject', val('qr-email-sub'));
                if (val('qr-email-body')) p.set('body', val('qr-email-body'));
                return `mailto:${to}${p.toString() ? '?' + p.toString() : ''}`;
            }
            case 'phone': {
                const num = val('qr-phone-input').replace(/\D/g, '');
                return num ? `tel:${val('qr-phone-code')}${num}` : '';
            }
            case 'sms': {
                const num = val('qr-sms-phone').replace(/\D/g, '');
                return num ? `SMSTO:${val('qr-sms-code')}${num}:${val('qr-sms-msg')}` : '';
            }
            case 'vcard': {
                const name = val('qr-vc-name');
                if (!name) return '';
                const lines = ['BEGIN:VCARD', 'VERSION:3.0', `FN:${name}`, `N:;${name};;;`];
                if (val('qr-vc-org')) lines.push(`ORG:${val('qr-vc-org')}`);
                if (val('qr-vc-phone')) lines.push(`TEL;TYPE=CELL:${val('qr-vc-phone')}`);
                if (val('qr-vc-email')) lines.push(`EMAIL:${val('qr-vc-email')}`);
                if (val('qr-vc-url')) lines.push(`URL:${normalizeUrl(val('qr-vc-url'))}`);
                lines.push('END:VCARD');
                return lines.join('\n');
            }
            default: return '';
        }
    }

    function buildQrOptions(payload, sizePx, marginOverride) {
        const useGrad = state.fg.toLowerCase() !== state.fg2.toLowerCase();
        const dotsOpts = useGrad
            ? {
                type: state.dotStyle,
                gradient: { type: 'linear', rotation: 45, colorStops: [{ offset: 0, color: state.fg }, { offset: 1, color: state.fg2 }] },
            }
            : { type: state.dotStyle, color: state.fg };
        return {
            width: sizePx,
            height: sizePx,
            data: payload,
            margin: typeof marginOverride === 'number' ? marginOverride : state.margin,
            qrOptions: { errorCorrectionLevel: state.ecc },
            dotsOptions: dotsOpts,
            backgroundOptions: { color: state.bg },
            cornersSquareOptions: { color: state.fg, type: state.cornerStyle },
            cornersDotOptions: { color: useGrad ? state.fg2 : state.fg, type: state.cornerStyle === 'dot' ? 'dot' : 'square' },
            image: state.logoData || undefined,
            imageOptions: { crossOrigin: 'anonymous', margin: 5, imageSize: 0.34, hideBackgroundDots: true },
        };
    }

    async function renderPosterToCanvas(targetCanvas, payload, outWidth) {
        if (document.fonts && document.fonts.ready) {
            try { await document.fonts.ready; } catch { /* ignore */ }
        }
        const qrMargin = state.posterKey === 'love_envelope' ? 6 : Math.max(4, Math.round(state.margin * 0.6));
        const tempQr = new QRCodeStyling({ ...buildQrOptions(payload, 520, qrMargin), type: 'canvas' });
        const blob = await tempQr.getRawData('png');
        const img = await new Promise((resolve, reject) => {
            const i = new Image();
            const u = URL.createObjectURL(blob);
            i.onload = () => { URL.revokeObjectURL(u); resolve(i); };
            i.onerror = reject;
            i.src = u;
        });
        window.DocBindQRPosters.renderToCanvas(targetCanvas, state.posterKey, img, {
            heading: state.posterHeading,
            subtitle: state.posterSubtitle,
            footer: state.posterFooter,
        }, outWidth);
    }

    function setStatus(kind) {
        if (kind === 'live') {
            statusBadge.innerHTML = '<span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Live';
            statusBadge.className = 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 text-[10px] font-bold border border-emerald-200/70';
        } else if (kind === 'hosted') {
            statusBadge.innerHTML = '<span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> 7-Day Link';
            statusBadge.className = 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-700 text-[10px] font-bold border border-amber-200/70';
        } else {
            statusBadge.innerHTML = '<span class="w-1.5 h-1.5 rounded-full bg-slate-400"></span> Waiting';
            statusBadge.className = 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-500 text-[10px] font-bold';
        }
    }

    let renderSeq = 0;
    let renderTimer = null;
    function scheduleRender() {
        clearTimeout(renderTimer);
        renderTimer = setTimeout(renderQR, 95);
    }

    async function renderQR() {
        const mySeq = ++renderSeq;
        const payload = buildPayload();
        state.currentPayload = payload;
        const posterMode = isPosterActive();
        const displayPayload = payload || 'https://docbind.in/qr-code-generator';

        if (!payload) {
            emptyHint.classList.remove('hidden');
            downloadBtn.disabled = true;
            copyImgBtn.disabled = true;
            setStatus('waiting');
        } else {
            emptyHint.classList.add('hidden');
            downloadBtn.disabled = false;
            copyImgBtn.disabled = false;
            setStatus(state.isHosted ? 'hosted' : 'live');
        }

        if (posterMode) {
            previewEl.classList.add('hidden');
            posterCanvas.classList.remove('hidden');
            posterCanvas.classList.toggle('opacity-35', !payload);
            posterCanvas.classList.toggle('opacity-100', Boolean(payload));
            try {
                await renderPosterToCanvas(posterCanvas, displayPayload, 720);
            } catch { /* fallback silently */ }
            if (mySeq !== renderSeq) return;
        } else {
            posterCanvas.classList.add('hidden');
            previewEl.classList.remove('hidden');
            qr.update(buildQrOptions(displayPayload, 224));
            previewEl.classList.toggle('opacity-20', !payload);
        }
    }

    function applyLogoPreset(presetName) {
        state.logoMode = 'preset';
        state.logoPreset = presetName;
        state.logoData = presetName === 'none' ? '' : svgToDataUri(LOGO_SVGS[presetName] || '');
        document.querySelectorAll('[data-logo-preset]').forEach(b => {
            b.classList.toggle('active', b.dataset.logoPreset === presetName);
        });
    }

    function selectType(type) {
        if (!TYPE_LABELS[type]) type = 'url';
        state.type = type;

        document.querySelectorAll('.qr-type-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.qrType === type);
        });
        document.querySelectorAll('.qr-panel').forEach(p => {
            p.classList.toggle('hidden', p.dataset.qrPanel !== type);
        });
        if (activeBadge) activeBadge.textContent = TYPE_LABELS[type];
        if (mobileActiveLabel) mobileActiveLabel.textContent = TYPE_LABELS[type];

        // Auto-clear mismatched platform icons (keep poster designs untouched!)
        const platformIcons = new Set(['whatsapp', 'instagram', 'youtube', 'wifi', 'upi', 'map']);
        if (state.logoMode === 'preset' && platformIcons.has(state.logoPreset) && state.logoPreset !== type) {
            applyLogoPreset(platformIcons.has(type) ? type : 'none');
        }

        if (middleScroll) middleScroll.scrollTo({ top: 0, behavior: 'smooth' });
        if (window.innerWidth < 1024 && sidebarEl && !sidebarEl.classList.contains('hidden')) {
            sidebarEl.classList.add('hidden');
            if (mobileCatChevron) mobileCatChevron.classList.remove('rotate-180');
        }
        renderQR();
    }

    // Template filter pills
    document.querySelectorAll('#qr-tpl-filters [data-tpl-cat]').forEach(btn => {
        btn.addEventListener('click', () => {
            state.tplCat = btn.dataset.tplCat;
            document.querySelectorAll('#qr-tpl-filters [data-tpl-cat]').forEach(b => b.classList.toggle('active', b === btn));
            renderTemplateGrid();
        });
    });

    if (frameToggle) {
        frameToggle.addEventListener('change', () => {
            if (frameToggle.checked && !state.posterKey) {
                // Default to Romantic Love card if toggled on from Classic!
                const love = TEMPLATES.find(t => t.id === 'love_envelope');
                if (love) applyTemplate(love);
                return;
            }
            state.usePoster = frameToggle.checked;
            updatePosterUI();
            renderQR();
        });
    }
    if (headingInput) headingInput.addEventListener('input', () => { state.posterHeading = headingInput.value; scheduleRender(); });
    if (subtitleInput) subtitleInput.addEventListener('input', () => { state.posterSubtitle = subtitleInput.value; scheduleRender(); });
    if (footerInput) footerInput.addEventListener('input', () => { state.posterFooter = footerInput.value; scheduleRender(); });

    // Sidebar collapse & mobile drawer
    if (sidebarCollapseBtn && sidebarEl) {
        sidebarCollapseBtn.addEventListener('click', () => sidebarEl.classList.toggle('is-collapsed'));
    }
    if (mobileCatToggle && sidebarEl) {
        mobileCatToggle.addEventListener('click', () => {
            const isHidden = sidebarEl.classList.toggle('hidden');
            if (mobileCatChevron) mobileCatChevron.classList.toggle('rotate-180', !isHidden);
        });
    }
    document.querySelectorAll('.qr-type-btn').forEach(btn => {
        btn.addEventListener('click', () => selectType(btn.dataset.qrType));
    });

    // Customize underline tabs
    document.querySelectorAll('[data-cust-tab]').forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.custTab;
            document.querySelectorAll('[data-cust-tab]').forEach(t => t.classList.toggle('active', t === tab));
            document.querySelectorAll('.qr-cust-panel').forEach(p => p.classList.toggle('hidden', p.dataset.custPanel !== target));
        });
    });

    // File mode switchers
    document.querySelectorAll('[data-file-mode]').forEach(btn => {
        btn.addEventListener('click', () => {
            const [kind, mode] = btn.dataset.fileMode.split(':');
            state.fileMode[kind] = mode;
            document.querySelectorAll(`[data-file-mode^="${kind}:"]`).forEach(b => b.classList.toggle('active', b === btn));
            document.getElementById(`qr-${kind}-upload-wrap`).classList.toggle('hidden', mode !== 'upload');
            document.getElementById(`qr-${kind}-url-wrap`).classList.toggle('hidden', mode !== 'url');
            renderQR();
        });
    });

    async function uploadQrFile(kind, file) {
        if (!file) return;
        const statusEl = document.getElementById(`qr-${kind}-status`);
        const fnameEl = document.getElementById(`qr-${kind}-filename`);
        const dz = document.getElementById(`qr-${kind}-dropzone`);
        const fd = new FormData();
        fd.append('file', file);
        fd.append('kind', kind);
        if (fnameEl) fnameEl.textContent = 'Uploading...';
        if (statusEl) statusEl.classList.remove('hidden');
        try {
            const res = await fetch('/api/qr-upload', { method: 'POST', body: fd });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Upload failed.');
            state.uploadedUrl[kind] = data.url;
            if (fnameEl) fnameEl.textContent = `${data.original_name} (${data.size_label})`;
            if (dz) dz.classList.add('hidden');
            showToast('File uploaded! QR ready.', 'success');
            renderQR();
        } catch (err) {
            state.uploadedUrl[kind] = '';
            if (statusEl) statusEl.classList.add('hidden');
            if (dz) dz.classList.remove('hidden');
            showToast(err.message || 'Upload failed.', 'error');
            renderQR();
        }
    }

    ['image', 'pdf'].forEach(kind => {
        const input = document.getElementById(`qr-${kind}-file`);
        const clearBtn = document.getElementById(`qr-${kind}-clear`);
        const statusEl = document.getElementById(`qr-${kind}-status`);
        const dz = document.getElementById(`qr-${kind}-dropzone`);
        if (input) input.addEventListener('change', e => {
            if (e.target.files?.[0]) uploadQrFile(kind, e.target.files[0]);
            input.value = '';
        });
        if (clearBtn) clearBtn.addEventListener('click', () => {
            state.uploadedUrl[kind] = '';
            statusEl.classList.add('hidden');
            dz.classList.remove('hidden');
            renderQR();
        });
    });

    // Geolocation helper
    const locBtn = document.getElementById('qr-use-location-btn');
    if (locBtn) locBtn.addEventListener('click', () => {
        if (!navigator.geolocation) return showToast('Geolocation not supported.', 'error');
        locBtn.disabled = true;
        locBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin text-primary"></i> Detecting...';
        navigator.geolocation.getCurrentPosition(
            pos => {
                document.getElementById('qr-map-link').value = '';
                document.getElementById('qr-map-lat').value = pos.coords.latitude.toFixed(6);
                document.getElementById('qr-map-lng').value = pos.coords.longitude.toFixed(6);
                locBtn.disabled = false;
                locBtn.innerHTML = '<i class="fa-solid fa-crosshairs text-primary"></i> Use Current Location';
                showToast('Location detected!', 'success');
                renderQR();
            },
            () => {
                locBtn.disabled = false;
                locBtn.innerHTML = '<i class="fa-solid fa-crosshairs text-primary"></i> Use Current Location';
                showToast('Location denied. Paste a Maps link instead.', 'error');
            }
        );
    });

    const textInput = document.getElementById('qr-text-input');
    const textCount = document.getElementById('qr-text-count');
    if (textInput && textCount) textInput.addEventListener('input', () => { textCount.textContent = `${textInput.value.length} / 1000`; });

    document.querySelectorAll('.qr-panel input, .qr-panel textarea, .qr-panel select').forEach(el => {
        if (el.type === 'file') return;
        el.addEventListener('input', scheduleRender);
        el.addEventListener('change', scheduleRender);
    });

    // Color presets & pickers
    document.querySelectorAll('.qr-preset-color').forEach(btn => {
        btn.addEventListener('click', () => {
            state.fg = btn.dataset.fg;
            state.fg2 = btn.dataset.fg2;
            state.bg = btn.dataset.bg;
            fgPicker.value = state.fg;
            fg2Picker.value = state.fg2;
            bgPicker.value = state.bg;
            renderQR();
        });
    });
    fgPicker.addEventListener('input', () => { state.fg = fgPicker.value; scheduleRender(); });
    fg2Picker.addEventListener('input', () => { state.fg2 = fg2Picker.value; scheduleRender(); });
    bgPicker.addEventListener('input', () => { state.bg = bgPicker.value; scheduleRender(); });

    document.querySelectorAll('[data-dot-style]').forEach(btn => {
        btn.addEventListener('click', () => {
            state.dotStyle = btn.dataset.dotStyle;
            document.querySelectorAll('[data-dot-style]').forEach(b => b.classList.toggle('active', b === btn));
            renderQR();
        });
    });
    document.querySelectorAll('[data-corner-style]').forEach(btn => {
        btn.addEventListener('click', () => {
            state.cornerStyle = btn.dataset.cornerStyle;
            document.querySelectorAll('[data-corner-style]').forEach(b => b.classList.toggle('active', b === btn));
            renderQR();
        });
    });

    document.querySelectorAll('[data-logo-preset]').forEach(btn => {
        btn.addEventListener('click', () => {
            applyLogoPreset(btn.dataset.logoPreset);
            renderQR();
        });
    });
    const logoUpload = document.getElementById('qr-logo-upload');
    if (logoUpload) logoUpload.addEventListener('change', e => {
        const f = e.target.files?.[0];
        if (!f) return;
        const reader = new FileReader();
        reader.onload = ev => {
            state.logoMode = 'custom';
            state.logoData = ev.target.result;
            document.querySelectorAll('[data-logo-preset]').forEach(b => b.classList.remove('active'));
            showToast('Custom logo added!', 'success');
            renderQR();
        };
        reader.readAsDataURL(f);
        logoUpload.value = '';
    });

    // Margin & ECC
    const marginSlider = document.getElementById('qr-margin');
    const marginVal = document.getElementById('qr-margin-val');
    marginSlider.addEventListener('input', () => {
        state.margin = parseInt(marginSlider.value, 10) || 0;
        marginVal.textContent = `${state.margin} px`;
        scheduleRender();
    });
    document.getElementById('qr-ecc').addEventListener('change', e => { state.ecc = e.target.value; renderQR(); });

    // Format & Size pill buttons
    document.querySelectorAll('#qr-format-group [data-fmt]').forEach(btn => {
        btn.addEventListener('click', () => {
            state.format = btn.dataset.fmt;
            document.querySelectorAll('#qr-format-group [data-fmt]').forEach(b => b.classList.toggle('active', b === btn));
            updatePosterUI();
        });
    });
    document.querySelectorAll('#qr-size-group [data-sz]').forEach(btn => {
        btn.addEventListener('click', () => {
            state.size = parseInt(btn.dataset.sz, 10) || 1000;
            if (sizeLabel) sizeLabel.textContent = `${state.size}×${state.size} px`;
            document.querySelectorAll('#qr-size-group [data-sz]').forEach(b => b.classList.toggle('active', b === btn));
        });
    });

    downloadBtn.addEventListener('click', async () => {
        if (!state.currentPayload) return;
        if (isPosterActive() && state.format !== 'svg') {
            try {
                const exportCanvas = document.createElement('canvas');
                await renderPosterToCanvas(exportCanvas, state.currentPayload, state.size);
                const mime = state.format === 'jpeg' ? 'image/jpeg' : (state.format === 'webp' ? 'image/webp' : 'image/png');
                const blob = await new Promise(resolve => exportCanvas.toBlob(resolve, mime, 0.96));
                const ext = state.format === 'jpeg' ? 'jpg' : state.format;
                const a = document.createElement('a');
                a.href = URL.createObjectURL(blob);
                a.download = `docbind_${state.type}_${state.activeTemplateId}.${ext}`;
                a.click();
                setTimeout(() => URL.revokeObjectURL(a.href), 1500);
                showToast(`Downloaded ${state.activeTemplateId} card (${exportCanvas.width}×${exportCanvas.height}px)!`, 'success');
                return;
            } catch {
                showToast('Poster export failed — downloading clean QR.', 'error');
            }
        }
        const exportQr = new QRCodeStyling({
            ...buildQrOptions(state.currentPayload, state.size),
            type: state.format === 'svg' ? 'svg' : 'canvas',
        });
        await exportQr.download({ name: `docbind_${state.type}_qr`, extension: state.format });
        showToast(`Downloaded ${state.format.toUpperCase()} (${state.size}×${state.size}px)`, 'success');
    });

    copyImgBtn.addEventListener('click', async () => {
        if (!state.currentPayload) return;
        if (!navigator.clipboard || !window.ClipboardItem) return showToast('Copy not supported here.', 'error');
        try {
            let blob;
            if (isPosterActive()) {
                const c = document.createElement('canvas');
                await renderPosterToCanvas(c, state.currentPayload, 1000);
                blob = await new Promise(resolve => c.toBlob(resolve, 'image/png'));
            } else {
                blob = await (new QRCodeStyling({ ...buildQrOptions(state.currentPayload, 1000), type: 'canvas' })).getRawData('png');
            }
            await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]);
            showToast('QR card copied!', 'success');
        } catch {
            showToast('Could not copy image.', 'error');
        }
    });

    renderTemplateGrid();
    updatePosterUI();
    selectType(state.type);
})();
