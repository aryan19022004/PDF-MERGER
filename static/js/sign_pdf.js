document.addEventListener('DOMContentLoaded', () => {
    const heroEl = document.getElementById('sign-hero');
    const uploadWrapper = document.getElementById('sign-upload-wrapper');
    const workspace = document.getElementById('sign-workspace');
    const changePdfBtn = document.getElementById('sign-change-pdf-btn');
    const fileInput = document.getElementById('sign-pdf-input');
    const fileNameEl = document.getElementById('sign-file-name');

    const prevBtn = document.getElementById('sign-prev-btn');
    const nextBtn = document.getElementById('sign-next-btn');
    const pageInd = document.getElementById('sign-page-ind');
    const scrollArea = document.getElementById('sign-scroll-area');
    const pageWrap = document.getElementById('sign-page-wrap');
    const pdfCanvas = document.getElementById('sign-pdf-canvas');
    const overlayLayer = document.getElementById('sign-overlay-layer');

    const tabBtns = document.querySelectorAll('.sig-tab');
    const tabDraw = document.getElementById('tab-draw');
    const tabType = document.getElementById('tab-type');
    const tabUpload = document.getElementById('tab-upload');

    const drawCanvas = document.getElementById('sig-draw-canvas');
    const drawCtx = drawCanvas.getContext('2d');
    const clearDrawBtn = document.getElementById('clear-draw-btn');

    const typeInput = document.getElementById('sig-type-input');
    const typeCanvas = document.getElementById('sig-type-canvas');
    const typeCtx = typeCanvas.getContext('2d');

    const uploadSigInput = document.getElementById('sig-upload-input');
    const removeWhiteBg = document.getElementById('remove-white-bg');
    const uploadPreviewWrap = document.getElementById('sig-upload-preview-wrap');
    const uploadPreviewImg = document.getElementById('sig-upload-preview');

    const placeSigBtn = document.getElementById('place-sig-btn');
    const placeDateBtn = document.getElementById('place-date-btn');
    const downloadBtn = document.getElementById('download-signed-btn');

    let pdfFile = null;
    let pdfDoc = null;
    let currentPage = 1; // 1-indexed for PDF.js
    let activeTab = 'draw';
    let drawInk = '#111827';
    let typeInk = '#111827';
    let hasDrawn = false;
    let uploadedRawImg = null;
    let uploadedPngData = null;

    // Placements stored in page-normalized ratios (0..1) so backend places accurately at any resolution
    // [{ id, page (0-indexed), x_ratio, y_ratio, w_ratio, h_ratio, image_data }]
    let placements = [];

    // Tabs
    tabBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
            activeTab = btn.dataset.tab;
            tabBtns.forEach((b) => {
                const active = b.dataset.tab === activeTab;
                b.classList.toggle('bg-white', active);
                b.classList.toggle('text-primary', active);
                b.classList.toggle('shadow-sm', active);
                b.classList.toggle('text-slate-600', !active);
            });
            tabDraw.classList.toggle('hidden', activeTab !== 'draw');
            tabType.classList.toggle('hidden', activeTab !== 'type');
            tabUpload.classList.toggle('hidden', activeTab !== 'upload');
        });
    });

    // Draw Canvas
    drawCtx.lineCap = 'round';
    drawCtx.lineJoin = 'round';
    drawCtx.lineWidth = 3;
    drawCtx.strokeStyle = drawInk;

    document.querySelectorAll('.ink-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            drawInk = btn.dataset.color;
            drawCtx.strokeStyle = drawInk;
            document.querySelectorAll('.ink-btn').forEach((b) => b.classList.remove('ring-2', 'ring-offset-1', 'ring-primary'));
            btn.classList.add('ring-2', 'ring-offset-1', 'ring-primary');
        });
    });

    let drawing = false;
    function getCanvasPt(canvas, e) {
        const rect = canvas.getBoundingClientRect();
        const clientX = e.touches ? e.touches[0].clientX : e.clientX;
        const clientY = e.touches ? e.touches[0].clientY : e.clientY;
        return {
            x: ((clientX - rect.left) / rect.width) * canvas.width,
            y: ((clientY - rect.top) / rect.height) * canvas.height,
        };
    }

    function startDraw(e) {
        e.preventDefault();
        drawing = true;
        hasDrawn = true;
        const pt = getCanvasPt(drawCanvas, e);
        drawCtx.beginPath();
        drawCtx.moveTo(pt.x, pt.y);
    }

    function moveDraw(e) {
        if (!drawing) return;
        e.preventDefault();
        const pt = getCanvasPt(drawCanvas, e);
        drawCtx.lineTo(pt.x, pt.y);
        drawCtx.stroke();
    }

    function endDraw() {
        drawing = false;
    }

    drawCanvas.addEventListener('mousedown', startDraw);
    drawCanvas.addEventListener('mousemove', moveDraw);
    window.addEventListener('mouseup', endDraw);
    drawCanvas.addEventListener('touchstart', startDraw, { passive: false });
    drawCanvas.addEventListener('touchmove', moveDraw, { passive: false });
    window.addEventListener('touchend', endDraw);

    clearDrawBtn.addEventListener('click', () => {
        drawCtx.clearRect(0, 0, drawCanvas.width, drawCanvas.height);
        hasDrawn = false;
    });

    // Type Canvas
    function renderTypedSignature() {
        typeCtx.clearRect(0, 0, typeCanvas.width, typeCanvas.height);
        const text = typeInput.value.trim();
        if (!text) return;
        typeCtx.fillStyle = typeInk;
        typeCtx.textAlign = 'center';
        typeCtx.textBaseline = 'middle';
        let fontSize = 54;
        typeCtx.font = `700 ${fontSize}px "Dancing Script", cursive`;
        while (typeCtx.measureText(text).width > typeCanvas.width - 24 && fontSize > 20) {
            fontSize -= 2;
            typeCtx.font = `700 ${fontSize}px "Dancing Script", cursive`;
        }
        typeCtx.fillText(text, typeCanvas.width / 2, typeCanvas.height / 2);
    }

    document.querySelectorAll('.type-ink-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            typeInk = btn.dataset.typeColor;
            document.querySelectorAll('.type-ink-btn').forEach((b) => b.classList.remove('ring-2', 'ring-offset-1', 'ring-primary'));
            btn.classList.add('ring-2', 'ring-offset-1', 'ring-primary');
            renderTypedSignature();
        });
    });
    typeInput.addEventListener('input', renderTypedSignature);

    // Upload Signature Image (+ optional white paper background removal)
    function processUploadedSignature() {
        if (!uploadedRawImg) return;
        const off = document.createElement('canvas');
        const maxW = 600;
        const scale = Math.min(1, maxW / uploadedRawImg.width);
        off.width = Math.max(1, Math.round(uploadedRawImg.width * scale));
        off.height = Math.max(1, Math.round(uploadedRawImg.height * scale));
        const octx = off.getContext('2d');
        octx.drawImage(uploadedRawImg, 0, 0, off.width, off.height);

        if (removeWhiteBg.checked) {
            const imgData = octx.getImageData(0, 0, off.width, off.height);
            const d = imgData.data;
            for (let i = 0; i < d.length; i += 4) {
                const brightness = (d[i] + d[i + 1] + d[i + 2]) / 3;
                if (brightness > 215) {
                    d[i + 3] = 0;
                } else if (brightness > 180) {
                    d[i + 3] = Math.round(((215 - brightness) / 35) * d[i + 3]);
                }
            }
            octx.putImageData(imgData, 0, 0);
        }

        uploadedPngData = off.toDataURL('image/png');
        uploadPreviewImg.src = uploadedPngData;
        uploadPreviewWrap.classList.remove('hidden');
    }

    uploadSigInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = (ev) => {
            const img = new Image();
            img.onload = () => {
                uploadedRawImg = img;
                processUploadedSignature();
            };
            img.src = ev.target.result;
        };
        reader.readAsDataURL(file);
    });
    removeWhiteBg.addEventListener('change', processUploadedSignature);

    function getCurrentSignaturePng() {
        if (activeTab === 'draw') {
            if (!hasDrawn) {
                window.showToast?.('Please draw your signature first.', 'error');
                return null;
            }
            return drawCanvas.toDataURL('image/png');
        }
        if (activeTab === 'type') {
            if (!typeInput.value.trim()) {
                window.showToast?.('Please type your name first.', 'error');
                return null;
            }
            renderTypedSignature();
            return typeCanvas.toDataURL('image/png');
        }
        if (!uploadedPngData) {
            window.showToast?.('Please upload a signature image first.', 'error');
            return null;
        }
        return uploadedPngData;
    }

    // PDF Upload & Rendering
    async function loadPdfFile(file) {
        if (!file || !(file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'))) {
            window.showToast?.('Please upload a valid PDF file.', 'error');
            return;
        }
        try {
            const buf = await file.arrayBuffer();
            pdfDoc = await pdfjsLib.getDocument({ data: buf }).promise;
            pdfFile = file;
            currentPage = 1;
            placements = [];
            fileNameEl.textContent = file.name;
            heroEl.classList.add('hidden');
            uploadWrapper.classList.add('hidden');
            workspace.classList.remove('hidden');
            await renderPage(currentPage);
        } catch (err) {
            window.showToast?.('Could not open PDF: ' + err.message, 'error');
        }
    }

    window.setupDropzone('sign-upload-zone', 'sign-pdf-input', (files) => {
        if (files && files[0]) loadPdfFile(files[0]);
    });
    changePdfBtn.addEventListener('click', () => fileInput.click());

    async function renderPage(num) {
        if (!pdfDoc) return;
        const page = await pdfDoc.getPage(num);
        const baseViewport = page.getViewport({ scale: 1.0 });
        const maxDisplayW = Math.max(320, scrollArea.clientWidth - 48);
        const scale = Math.min(1.5, maxDisplayW / baseViewport.width);
        const viewport = page.getViewport({ scale });

        pdfCanvas.width = Math.round(viewport.width);
        pdfCanvas.height = Math.round(viewport.height);
        pageWrap.style.width = `${pdfCanvas.width}px`;
        pageWrap.style.height = `${pdfCanvas.height}px`;

        await page.render({
            canvasContext: pdfCanvas.getContext('2d'),
            viewport,
        }).promise;

        pageInd.textContent = `Page ${num} of ${pdfDoc.numPages}`;
        prevBtn.disabled = num <= 1;
        nextBtn.disabled = num >= pdfDoc.numPages;
        renderOverlays();
    }

    function renderOverlays() {
        overlayLayer.innerHTML = '';
        const cw = pdfCanvas.width;
        const ch = pdfCanvas.height;

        placements
            .filter((p) => p.page === currentPage - 1)
            .forEach((p) => {
                const el = document.createElement('div');
                el.className = 'sig-overlay';
                el.style.left = `${p.x_ratio * cw}px`;
                el.style.top = `${p.y_ratio * ch}px`;
                el.style.width = `${p.w_ratio * cw}px`;
                el.style.height = `${p.h_ratio * ch}px`;

                const img = document.createElement('img');
                img.src = p.image_data;
                el.appendChild(img);

                const del = document.createElement('button');
                del.type = 'button';
                del.className = 'sig-remove';
                del.title = 'Remove';
                del.innerHTML = '<i class="fa-solid fa-xmark"></i>';
                del.addEventListener('mousedown', (e) => e.stopPropagation());
                del.addEventListener('click', (e) => {
                    e.stopPropagation();
                    placements = placements.filter((item) => item.id !== p.id);
                    renderOverlays();
                });
                el.appendChild(del);

                const resizer = document.createElement('div');
                resizer.className = 'sig-resize';
                el.appendChild(resizer);

                // Drag move
                el.addEventListener('mousedown', (e) => {
                    if (e.target === resizer || e.target === del || del.contains(e.target)) return;
                    e.preventDefault();
                    const startX = e.clientX;
                    const startY = e.clientY;
                    const startLeft = p.x_ratio * cw;
                    const startTop = p.y_ratio * ch;
                    const onMove = (me) => {
                        const nx = Math.max(0, Math.min(cw - p.w_ratio * cw, startLeft + (me.clientX - startX)));
                        const ny = Math.max(0, Math.min(ch - p.h_ratio * ch, startTop + (me.clientY - startY)));
                        p.x_ratio = nx / cw;
                        p.y_ratio = ny / ch;
                        el.style.left = `${nx}px`;
                        el.style.top = `${ny}px`;
                    };
                    const onUp = () => {
                        document.removeEventListener('mousemove', onMove);
                        document.removeEventListener('mouseup', onUp);
                    };
                    document.addEventListener('mousemove', onMove);
                    document.addEventListener('mouseup', onUp);
                });

                // Resize
                resizer.addEventListener('mousedown', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    const startX = e.clientX;
                    const startW = p.w_ratio * cw;
                    const aspect = (p.h_ratio * ch) / Math.max(1, startW);
                    const onMove = (me) => {
                        const nw = Math.max(40, Math.min(cw - p.x_ratio * cw, startW + (me.clientX - startX)));
                        const nh = Math.min(ch - p.y_ratio * ch, nw * aspect);
                        p.w_ratio = nw / cw;
                        p.h_ratio = nh / ch;
                        el.style.width = `${nw}px`;
                        el.style.height = `${nh}px`;
                    };
                    const onUp = () => {
                        document.removeEventListener('mousemove', onMove);
                        document.removeEventListener('mouseup', onUp);
                    };
                    document.addEventListener('mousemove', onMove);
                    document.addEventListener('mouseup', onUp);
                });

                overlayLayer.appendChild(el);
            });
    }

    prevBtn.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage -= 1;
            renderPage(currentPage);
        }
    });
    nextBtn.addEventListener('click', () => {
        if (pdfDoc && currentPage < pdfDoc.numPages) {
            currentPage += 1;
            renderPage(currentPage);
        }
    });

    placeSigBtn.addEventListener('click', () => {
        if (!pdfDoc) return;
        const dataUrl = getCurrentSignaturePng();
        if (!dataUrl) return;
        placements.push({
            id: `sig_${Date.now()}_${Math.floor(Math.random() * 1000)}`,
            page: currentPage - 1,
            x_ratio: 0.6,
            y_ratio: 0.78,
            w_ratio: 0.28,
            h_ratio: 0.1,
            image_data: dataUrl,
        });
        renderOverlays();
        window.showToast?.('Drag signature to position, resize from corner!', 'success');
    });

    placeDateBtn.addEventListener('click', () => {
        if (!pdfDoc) return;
        const today = new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
        const dc = document.createElement('canvas');
        dc.width = 240;
        dc.height = 50;
        const ctx = dc.getContext('2d');
        ctx.font = '600 26px Inter, Arial, sans-serif';
        ctx.fillStyle = '#111827';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(today, 120, 26);

        placements.push({
            id: `date_${Date.now()}`,
            page: currentPage - 1,
            x_ratio: 0.62,
            y_ratio: 0.89,
            w_ratio: 0.22,
            h_ratio: 0.045,
            image_data: dc.toDataURL('image/png'),
        });
        renderOverlays();
    });

    downloadBtn.addEventListener('click', async () => {
        if (!pdfFile) return;
        if (placements.length === 0) {
            window.showToast?.('Click "Place Signature on Page" first!', 'error');
            return;
        }
        const btnText = downloadBtn.querySelector('.btn-text');
        const spinner = downloadBtn.querySelector('.spinner');
        downloadBtn.disabled = true;
        btnText.textContent = 'Signing PDF...';
        spinner.classList.remove('hidden');

        try {
            const fd = new FormData();
            fd.append('pdf_file', pdfFile);
            fd.append('placements', JSON.stringify(placements));

            const res = await fetch('/api/sign-pdf', { method: 'POST', body: fd });
            if (!res.ok) {
                let errMsg = `Signing failed (HTTP ${res.status})`;
                try {
                    const d = await res.json();
                    if (d.error) errMsg = d.error;
                } catch {}
                throw new Error(errMsg);
            }

            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = `Signed_${pdfFile.name}`;
            document.body.appendChild(a);
            a.click();
            URL.revokeObjectURL(url);
            document.body.removeChild(a);
            window.showToast?.('Signed PDF downloaded!', 'success');
        } catch (err) {
            window.showToast?.(err.message || 'Signing failed.', 'error');
        } finally {
            downloadBtn.disabled = false;
            btnText.innerHTML = '<i class="fa-solid fa-download mr-1"></i> Sign &amp; Download PDF';
            spinner.classList.add('hidden');
        }
    });
});
