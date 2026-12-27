// editor.js - Design-Preserving Interactive PDF Editor

document.addEventListener('DOMContentLoaded', () => {
    const heroEl = document.getElementById('edit-hero');
    const uploadWrapper = document.getElementById('edit-upload-wrapper');
    const seoWrapper = document.getElementById('edit-seo-wrapper');
    const workspace = document.getElementById('editor-workspace');

    const fileInput = document.getElementById('edit-pdf-input');
    const openNewBtn = document.getElementById('open-new-pdf-btn');
    const filenameLabel = document.getElementById('active-filename');
    const pageDimsLabel = document.getElementById('active-page-dims');

    const addTextBtn = document.getElementById('add-text-btn');
    const undoBtn = document.getElementById('undo-btn');
    const savePdfBtn = document.getElementById('save-pdf-btn');

    const styleToolbar = document.getElementById('style-toolbar');
    const fontSelect = document.getElementById('font-family');
    const sizeInput = document.getElementById('font-size');
    const colorInput = document.getElementById('text-color');
    const btnBold = document.getElementById('btn-bold');
    const btnItalic = document.getElementById('btn-italic');
    const btnUnderline = document.getElementById('btn-underline');
    const btnDeleteText = document.getElementById('delete-text-btn');
    const selectionInfo = document.getElementById('selection-info');

    const canvasContainer = document.getElementById('canvas-container');
    const pageImg = document.getElementById('pdf-page-img');
    const textLayer = document.getElementById('text-layer');

    const btnZoomOut = document.getElementById('zoom-out-btn');
    const btnZoomIn = document.getElementById('zoom-in-btn');
    const zoomLvl = document.getElementById('zoom-level');
    const btnPrev = document.getElementById('prev-page-btn');
    const btnNext = document.getElementById('next-page-btn');
    const pageInd = document.getElementById('page-indicator');
    const editsBadge = document.getElementById('edits-count-badge');
    const btnDeletePage = document.getElementById('delete-page-btn');

    // State
    let sessionId = null;
    let totalPages = 0;
    let currentPage = 0; // 0-indexed
    let currentScale = 1.0;
    let pageWidthPt = 595;
    let pageHeightPt = 842;

    // Cache of loaded page data from backend: { [pageNum]: { image, width, height, blocks } }
    let pageCache = {};
    // Per-page edit state: { [pageNum]: { modified: Map<id, editObj>, deletedOrig: Map<id, bbox>, added: Map<id, editObj>, history: [] } }
    let pageEdits = {};
    let selectedId = null;
    let selectedKind = null; // 'orig' | 'new'
    let dragState = null;

    function cssFontForGroup(group) {
        if (group === 'times') return '"Times New Roman", Times, serif';
        if (group === 'courier') return '"Courier New", Courier, monospace';
        return 'Helvetica, Arial, sans-serif';
    }

    function ensurePageState(pIdx) {
        if (!pageEdits[pIdx]) {
            pageEdits[pIdx] = {
                modified: new Map(),
                deletedOrig: new Map(),
                added: new Map(),
                history: [],
            };
        }
        return pageEdits[pIdx];
    }

    function snapshotPageState(pIdx) {
        const st = ensurePageState(pIdx);
        st.history.push({
            modified: new Map(Array.from(st.modified.entries()).map(([k, v]) => [k, { ...v }])),
            deletedOrig: new Map(Array.from(st.deletedOrig.entries()).map(([k, v]) => [k, [...v]])),
            added: new Map(Array.from(st.added.entries()).map(([k, v]) => [k, { ...v }])),
        });
        if (st.history.length > 30) st.history.shift();
        updateUndoAndCount();
    }

    function countTotalEdits() {
        let total = 0;
        Object.values(pageEdits).forEach((st) => {
            total += st.modified.size + st.deletedOrig.size + st.added.size;
        });
        return total;
    }

    function updateUndoAndCount() {
        const st = ensurePageState(currentPage);
        undoBtn.disabled = st.history.length === 0;
        const total = countTotalEdits();
        if (total > 0) {
            editsBadge.textContent = `${total} edit${total === 1 ? '' : 's'}`;
            editsBadge.classList.remove('hidden');
        } else {
            editsBadge.classList.add('hidden');
        }
    }

    function setToggleBtn(btn, active) {
        btn.classList.toggle('bg-primary', active);
        btn.classList.toggle('text-white', active);
        btn.classList.toggle('border-primary', active);
        btn.classList.toggle('bg-white', !active);
        btn.classList.toggle('text-slate-700', !active);
        btn.classList.toggle('border-slate-300', !active);
    }

    function updateToolbarUI(editObj, rawFontName) {
        if (!editObj) {
            styleToolbar.classList.add('opacity-50', 'pointer-events-none');
            selectionInfo.textContent = 'Click any text on the page to edit it in place.';
            return;
        }
        styleToolbar.classList.remove('opacity-50', 'pointer-events-none');
        fontSelect.value = editObj.fontFamily || 'helvetica';
        sizeInput.value = Number(editObj.fontSize || 12);
        colorInput.value = (editObj.color || '#000000').toLowerCase();
        setToggleBtn(btnBold, !!editObj.bold);
        setToggleBtn(btnItalic, !!editObj.italic);
        setToggleBtn(btnUnderline, !!editObj.underline);
        const origLabel = rawFontName ? `Original: ${rawFontName} • ` : '';
        selectionInfo.textContent = `${origLabel}${editObj.fontSize} pt`;
    }

    function getActiveEditRecord() {
        if (!selectedId) return null;
        const st = ensurePageState(currentPage);
        if (selectedKind === 'new') {
            return st.added.get(selectedId) || null;
        }
        if (st.modified.has(selectedId)) {
            return st.modified.get(selectedId);
        }
        const pageData = pageCache[currentPage];
        const orig = pageData?.blocks?.find((b) => b.id === selectedId);
        if (!orig) return null;
        return {
            id: orig.id,
            text: orig.text,
            orig_bbox: [...orig.bbox],
            new_bbox: [...orig.bbox],
            origin: [...orig.origin],
            fontFamily: orig.fontGroup || 'helvetica',
            fontSize: orig.size || 12,
            color: orig.color || '#000000',
            bold: !!orig.bold,
            italic: !!orig.italic,
            underline: false,
            rawFont: orig.font,
        };
    }

    function cleanupOldSession() {
        if (sessionId) {
            const old = sessionId;
            sessionId = null;
            fetch(`/api/edit_session/${encodeURIComponent(old)}`, { method: 'DELETE' }).catch(() => {});
        }
    }

    async function uploadPdfFile(file) {
        if (!file || !(file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'))) {
            window.showToast?.('Please select a valid PDF file.', 'error');
            return;
        }

        cleanupOldSession();
        const formData = new FormData();
        formData.append('edit_pdf', file);

        try {
            window.showToast?.('Loading PDF for editing...', 'success');
            const res = await fetch('/api/upload_edit', { method: 'POST', body: formData });
            const data = await res.json();
            if (!res.ok || data.error) {
                throw new Error(data.error || 'Upload failed');
            }

            sessionId = data.session_id;
            totalPages = data.total_pages;
            currentPage = 0;
            currentScale = 1.0;
            pageCache = {};
            pageEdits = {};
            selectedId = null;
            selectedKind = null;

            filenameLabel.textContent = file.name;
            heroEl.classList.add('hidden');
            uploadWrapper.classList.add('hidden');
            seoWrapper.classList.add('hidden');
            workspace.classList.remove('hidden');

            await loadAndRenderPage(currentPage);
        } catch (err) {
            window.showToast?.('Upload failed: ' + err.message, 'error');
        }
    }

    window.setupDropzone('edit-upload-zone', 'edit-pdf-input', (files) => {
        if (files && files[0]) uploadPdfFile(files[0]);
    });

    openNewBtn.addEventListener('click', () => {
        fileInput.click();
    });

    async function loadAndRenderPage(pIdx) {
        if (!sessionId || pIdx < 0 || pIdx >= totalPages) return;
        currentPage = pIdx;
        selectedId = null;
        selectedKind = null;
        updateToolbarUI(null);

        if (!pageCache[pIdx]) {
            const res = await fetch(`/api/page_data/${encodeURIComponent(sessionId)}/${pIdx}`);
            const data = await res.json();
            if (!res.ok || data.error) {
                throw new Error(data.error || 'Failed to load page');
            }
            pageCache[pIdx] = data;
        }

        renderCurrentPage();
    }

    function computeFitScale(wPt) {
        const containerW = document.getElementById('canvas-scroll-area').clientWidth - 64;
        if (containerW > 200 && wPt > 0) {
            return Math.min(1.5, Math.max(0.5, containerW / wPt));
        }
        return 1.0;
    }

    const PAGE_RIGHT_MARGIN_PT = 28;

    function computeAvailableWidthPt(leftPt) {
        return Math.max(40, pageWidthPt - leftPt - PAGE_RIGHT_MARGIN_PT);
    }

    function applyBoxVisualStyles(box, rec, scale, isModifiedOrNew) {
        const x = rec.new_bbox[0] * scale;
        const y = rec.new_bbox[1] * scale;
        box.style.left = `${x}px`;
        box.style.top = `${y}px`;
        box.style.fontFamily = cssFontForGroup(rec.fontFamily);
        box.style.fontSize = `${rec.fontSize * scale}px`;
        box.style.fontWeight = rec.bold ? '700' : '400';
        box.style.fontStyle = rec.italic ? 'italic' : 'normal';
        box.style.textDecoration = rec.underline ? 'underline' : 'none';
        box.style.color = isModifiedOrNew ? (rec.color || '#000000') : 'transparent';
        if (isModifiedOrNew) {
            const availPt = computeAvailableWidthPt(rec.new_bbox[0]);
            rec.maxWidth = availPt;
            box.classList.add('is-modified');
            box.style.width = 'auto';
            box.style.height = 'auto';
            box.style.maxWidth = `${availPt * scale}px`;
            box.style.minWidth = `${Math.max(20, Math.min(availPt, rec.orig_bbox ? (rec.orig_bbox[2] - rec.orig_bbox[0]) : 30) * scale)}px`;
            box.style.minHeight = `${Math.max(12, (rec.orig_bbox ? (rec.orig_bbox[3] - rec.orig_bbox[1]) : rec.fontSize) * scale)}px`;
        } else {
            box.classList.remove('is-modified');
            box.style.maxWidth = 'none';
            box.style.width = `${Math.max(10, (rec.orig_bbox[2] - rec.orig_bbox[0]) * scale)}px`;
            box.style.height = `${Math.max(10, (rec.orig_bbox[3] - rec.orig_bbox[1]) * scale)}px`;
        }
    }

    function attachDragHandle(box, rec, kind) {
        const existing = box.querySelector('.drag-pill');
        if (existing) existing.remove();

        const pill = document.createElement('div');
        pill.className = 'drag-pill';
        pill.contentEditable = 'false';
        const icon = document.createElement('i');
        icon.className = 'fa-solid fa-up-down-left-right';
        const label = document.createElement('span');
        label.textContent = 'Move';
        pill.appendChild(icon);
        pill.appendChild(label);

        pill.addEventListener('mousedown', (e) => {
            e.preventDefault();
            e.stopPropagation();
            snapshotPageState(currentPage);
            dragState = {
                box,
                rec,
                kind,
                startX: e.clientX,
                startY: e.clientY,
                origLeft: rec.new_bbox[0],
                origTop: rec.new_bbox[1],
                origOriginX: rec.origin[0],
                origOriginY: rec.origin[1],
            };
        });

        box.appendChild(pill);
    }

    function selectBox(box, rec, kind) {
        if (selectedId && selectedId !== rec.id) {
            deselectAll();
        }
        selectedId = rec.id;
        selectedKind = kind;
        box.classList.add('is-selected');
        attachDragHandle(box, rec, kind);
        updateToolbarUI(rec, rec.rawFont);
    }

    function deselectAll() {
        textLayer.querySelectorAll('.pdf-text-box.is-selected').forEach((el) => {
            el.classList.remove('is-selected');
            const pill = el.querySelector('.drag-pill');
            if (pill) pill.remove();
        });
        selectedId = null;
        selectedKind = null;
        updateToolbarUI(null);
    }

    function buildTextBox(rec, kind, isModifiedOrNew) {
        const box = document.createElement('div');
        box.className = 'pdf-text-box';
        if (kind === 'new') box.classList.add('is-new');
        box.dataset.id = rec.id;
        box.dataset.kind = kind;

        const editable = document.createElement('span');
        editable.className = 'pdf-editable-content';
        editable.contentEditable = 'true';
        editable.spellcheck = false;
        editable.textContent = rec.text;
        box.appendChild(editable);

        applyBoxVisualStyles(box, rec, currentScale, isModifiedOrNew);

        editable.addEventListener('focus', () => {
            const st = ensurePageState(currentPage);
            const activeRec = kind === 'new'
                ? (st.added.get(rec.id) || rec)
                : (st.modified.get(rec.id) || { ...rec, orig_bbox: [...rec.orig_bbox], new_bbox: [...rec.new_bbox], origin: [...rec.origin] });
            selectBox(box, activeRec, kind);
        });

        let hasSnapshottedThisFocus = false;
        editable.addEventListener('focus', () => { hasSnapshottedThisFocus = false; });

        editable.addEventListener('input', () => {
            const st = ensurePageState(currentPage);
            if (!hasSnapshottedThisFocus) {
                snapshotPageState(currentPage);
                hasSnapshottedThisFocus = true;
            }
            const newText = (editable.innerText || '').replace(/\u00A0/g, ' ');
            if (kind === 'new') {
                const entry = st.added.get(rec.id) || rec;
                entry.text = newText;
                st.added.set(rec.id, entry);
            } else {
                const entry = st.modified.get(rec.id) || {
                    ...rec,
                    orig_bbox: [...rec.orig_bbox],
                    new_bbox: [...rec.new_bbox],
                    origin: [...rec.origin],
                };
                entry.text = newText;
                st.modified.set(rec.id, entry);
                applyBoxVisualStyles(box, entry, currentScale, true);
                attachDragHandle(box, entry, kind);
            }
            updateUndoAndCount();
        });

        return box;
    }

    function renderCurrentPage() {
        const data = pageCache[currentPage];
        if (!data) return;

        pageWidthPt = data.width;
        pageHeightPt = data.height;
        pageDimsLabel.textContent = `${Math.round(pageWidthPt)} × ${Math.round(pageHeightPt)} pt (original size preserved)`;
        pageInd.textContent = `Page ${currentPage + 1} of ${totalPages}`;
        btnPrev.disabled = currentPage <= 0;
        btnNext.disabled = currentPage >= totalPages - 1;
        zoomLvl.textContent = `${Math.round(currentScale * 100)}%`;

        const wPx = pageWidthPt * currentScale;
        const hPx = pageHeightPt * currentScale;
        canvasContainer.style.width = `${wPx}px`;
        canvasContainer.style.height = `${hPx}px`;
        pageImg.src = data.image;
        textLayer.innerHTML = '';

        const st = ensurePageState(currentPage);

        // Render original blocks
        (data.blocks || []).forEach((orig) => {
            if (st.deletedOrig.has(orig.id)) return;
            const mod = st.modified.get(orig.id);
            const rec = mod || {
                id: orig.id,
                text: orig.text,
                orig_bbox: [...orig.bbox],
                new_bbox: [...orig.bbox],
                origin: [...orig.origin],
                fontFamily: orig.fontGroup || 'helvetica',
                fontSize: orig.size || 12,
                color: orig.color || '#000000',
                bold: !!orig.bold,
                italic: !!orig.italic,
                underline: false,
                rawFont: orig.font,
            };
            const box = buildTextBox(rec, 'orig', !!mod);
            textLayer.appendChild(box);
        });

        // Render newly added blocks
        st.added.forEach((rec) => {
            const box = buildTextBox(rec, 'new', true);
            textLayer.appendChild(box);
        });

        updateUndoAndCount();
    }

    // Global drag handlers
    document.addEventListener('mousemove', (e) => {
        if (!dragState) return;
        const dxPt = (e.clientX - dragState.startX) / currentScale;
        const dyPt = (e.clientY - dragState.startY) / currentScale;
        const rec = dragState.rec;
        const wPt = rec.new_bbox[2] - rec.new_bbox[0];
        const hPt = rec.new_bbox[3] - rec.new_bbox[1];
        const newX = Math.max(0, Math.min(pageWidthPt - 10, dragState.origLeft + dxPt));
        const newY = Math.max(0, Math.min(pageHeightPt - 10, dragState.origTop + dyPt));

        rec.new_bbox = [newX, newY, newX + wPt, newY + hPt];
        rec.origin = [dragState.origOriginX + (newX - dragState.origLeft), dragState.origOriginY + (newY - dragState.origTop)];

        const st = ensurePageState(currentPage);
        if (dragState.kind === 'new') {
            st.added.set(rec.id, rec);
        } else {
            st.modified.set(rec.id, rec);
        }
        applyBoxVisualStyles(dragState.box, rec, currentScale, true);
        updateUndoAndCount();
    });

    document.addEventListener('mouseup', () => {
        dragState = null;
    });

    textLayer.addEventListener('mousedown', (e) => {
        if (e.target === textLayer) {
            deselectAll();
        }
    });

    // Style toolbar handlers
    function mutateSelectedStyle(mutator) {
        if (!selectedId) return;
        const st = ensurePageState(currentPage);
        const rec = getActiveEditRecord();
        if (!rec) return;

        snapshotPageState(currentPage);
        mutator(rec);

        if (selectedKind === 'new') {
            st.added.set(rec.id, rec);
        } else {
            st.modified.set(rec.id, rec);
        }

        const box = textLayer.querySelector(`.pdf-text-box[data-id="${CSS.escape(rec.id)}"]`);
        if (box) {
            applyBoxVisualStyles(box, rec, currentScale, true);
            attachDragHandle(box, rec, selectedKind);
        }
        updateToolbarUI(rec, rec.rawFont);
        updateUndoAndCount();
    }

    fontSelect.addEventListener('change', () => mutateSelectedStyle((r) => { r.fontFamily = fontSelect.value; }));
    sizeInput.addEventListener('change', () => {
        const val = Math.max(4, Math.min(144, parseFloat(sizeInput.value) || 12));
        mutateSelectedStyle((r) => { r.fontSize = val; });
    });
    colorInput.addEventListener('input', () => mutateSelectedStyle((r) => { r.color = colorInput.value; }));
    btnBold.addEventListener('click', () => mutateSelectedStyle((r) => { r.bold = !r.bold; }));
    btnItalic.addEventListener('click', () => mutateSelectedStyle((r) => { r.italic = !r.italic; }));
    btnUnderline.addEventListener('click', () => mutateSelectedStyle((r) => { r.underline = !r.underline; }));

    btnDeleteText.addEventListener('click', () => {
        if (!selectedId) return;
        const st = ensurePageState(currentPage);
        snapshotPageState(currentPage);
        if (selectedKind === 'new') {
            st.added.delete(selectedId);
        } else {
            const pageData = pageCache[currentPage];
            const orig = pageData?.blocks?.find((b) => b.id === selectedId);
            if (orig) st.deletedOrig.set(selectedId, [...orig.bbox]);
            st.modified.delete(selectedId);
        }
        selectedId = null;
        selectedKind = null;
        updateToolbarUI(null);
        renderCurrentPage();
    });

    // Add New Text
    addTextBtn.addEventListener('click', () => {
        if (!sessionId) return;
        const st = ensurePageState(currentPage);
        snapshotPageState(currentPage);
        const id = `new_${Date.now()}_${Math.floor(Math.random() * 1000)}`;
        const x = Math.round(pageWidthPt * 0.25);
        const y = Math.round(pageHeightPt * 0.25);
        const rec = {
            id,
            text: 'New Text',
            orig_bbox: null,
            new_bbox: [x, y, x + 120, y + 18],
            origin: [x, y + 14],
            fontFamily: 'helvetica',
            fontSize: 14,
            color: '#000000',
            bold: false,
            italic: false,
            underline: false,
            rawFont: 'New Text',
        };
        st.added.set(id, rec);
        renderCurrentPage();
        const box = textLayer.querySelector(`.pdf-text-box[data-id="${CSS.escape(id)}"]`);
        if (box) {
            const editable = box.querySelector('.pdf-editable-content');
            editable.focus();
            const range = document.createRange();
            range.selectNodeContents(editable);
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(range);
        }
    });

    // Undo
    undoBtn.addEventListener('click', () => {
        const st = ensurePageState(currentPage);
        if (st.history.length === 0) return;
        const prev = st.history.pop();
        st.modified = prev.modified;
        st.deletedOrig = prev.deletedOrig;
        st.added = prev.added;
        selectedId = null;
        selectedKind = null;
        updateToolbarUI(null);
        renderCurrentPage();
    });

    // Zoom & Navigation
    btnZoomIn.addEventListener('click', () => {
        if (currentScale < 2.0) {
            currentScale = Math.round((currentScale + 0.15) * 100) / 100;
            renderCurrentPage();
        }
    });
    btnZoomOut.addEventListener('click', () => {
        if (currentScale > 0.5) {
            currentScale = Math.round((currentScale - 0.15) * 100) / 100;
            renderCurrentPage();
        }
    });
    btnPrev.addEventListener('click', () => {
        if (currentPage > 0) loadAndRenderPage(currentPage - 1).catch((e) => window.showToast?.(e.message, 'error'));
    });
    btnNext.addEventListener('click', () => {
        if (currentPage < totalPages - 1) loadAndRenderPage(currentPage + 1).catch((e) => window.showToast?.(e.message, 'error'));
    });

    // Delete Page
    btnDeletePage.addEventListener('click', async () => {
        if (!sessionId || totalPages <= 1) {
            window.showToast?.('Cannot delete the only remaining page.', 'error');
            return;
        }
        if (!confirm(`Delete Page ${currentPage + 1} permanently?`)) return;

        try {
            const res = await fetch('/api/delete_page', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: sessionId, page_num: currentPage }),
            });
            const data = await res.json();
            if (!res.ok || data.error) throw new Error(data.error || 'Delete failed');

            totalPages = data.total_pages;
            pageCache = {};
            pageEdits = {};
            if (currentPage >= totalPages) currentPage = totalPages - 1;
            window.showToast?.('Page deleted.', 'success');
            await loadAndRenderPage(currentPage);
        } catch (err) {
            window.showToast?.('Delete failed: ' + err.message, 'error');
        }
    });

    // Export Edited PDF
    savePdfBtn.addEventListener('click', async () => {
        if (!sessionId) return;
        const btnText = savePdfBtn.querySelector('.btn-text');
        const spinner = savePdfBtn.querySelector('.spinner');
        savePdfBtn.disabled = true;
        btnText.textContent = 'Exporting...';
        spinner.classList.remove('hidden');

        try {
            for (const [pIdxStr, st] of Object.entries(pageEdits)) {
                const deleted = [];
                const edits = [];

                st.deletedOrig.forEach((bbox) => deleted.push(bbox));
                st.modified.forEach((rec) => {
                    if (rec.orig_bbox) deleted.push(rec.orig_bbox);
                    if (rec.text && rec.text.length > 0) edits.push(rec);
                });
                st.added.forEach((rec) => {
                    if (rec.text && rec.text.length > 0) edits.push(rec);
                });

                if (deleted.length === 0 && edits.length === 0) continue;

                const res = await fetch('/api/save_edit', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        session_id: sessionId,
                        page_num: parseInt(pIdxStr, 10),
                        edits,
                        deleted,
                    }),
                });
                const resData = await res.json();
                if (!res.ok || resData.error) throw new Error(resData.error || 'Save failed');
            }

            // Trigger download
            const dlRes = await fetch(`/api/download_edit/${encodeURIComponent(sessionId)}`);
            if (!dlRes.ok) throw new Error('Failed to download edited PDF');
            const blob = await dlRes.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = `edited_${filenameLabel.textContent || 'document.pdf'}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            // Reset cached state to reflect exported edits cleanly
            pageCache = {};
            pageEdits = {};
            await loadAndRenderPage(currentPage);
            window.showToast?.('Edited PDF downloaded!', 'success');
        } catch (err) {
            window.showToast?.('Export failed: ' + err.message, 'error');
        } finally {
            savePdfBtn.disabled = false;
            btnText.innerHTML = '<i class="fa-solid fa-download mr-1"></i> Export PDF';
            spinner.classList.add('hidden');
        }
    });

    window.addEventListener('beforeunload', () => {
        if (sessionId) {
            navigator.sendBeacon(`/api/edit_session/${encodeURIComponent(sessionId)}`);
        }
    });
});
