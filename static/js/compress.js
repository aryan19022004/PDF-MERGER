document.addEventListener('DOMContentLoaded', () => {
    const uploadZone = document.getElementById('compress-upload-zone');
    const compressForm = document.getElementById('compress-form');
    const formFileInput = document.getElementById('compress-form-file');
    const fileNameDisplay = document.getElementById('compress-file-name');
    const fileSizeDisplay = document.getElementById('compress-file-size');
    const removeBtn = document.getElementById('remove-compress-file');

    const presetButtons = document.querySelectorAll('.preset-btn');
    const targetInput = document.getElementById('target-kb-input');

    const submitBtn = document.getElementById('compress-submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const spinner = submitBtn.querySelector('.spinner');

    const resultCard = document.getElementById('compress-result');
    const statusBadge = document.getElementById('result-status-badge');
    const resultNote = document.getElementById('result-note');
    const savedPctEl = document.getElementById('result-saved-pct');
    const origSizeEl = document.getElementById('result-orig-size');
    const newSizeEl = document.getElementById('result-new-size');
    const downloadBtn = document.getElementById('download-compressed-btn');
    const anotherBtn = document.getElementById('compress-another-btn');

    let currentBlobUrl = null;
    let currentDownloadName = 'compressed.pdf';

    function formatBytes(bytes) {
        if (!Number.isFinite(bytes) || bytes <= 0) return '0 B';
        if (bytes < 1024) return `${bytes} B`;
        const kb = bytes / 1024;
        if (kb < 1024) return `${kb.toFixed(1)} KB`;
        return `${(kb / 1024).toFixed(2)} MB`;
    }

    function setActivePreset(value) {
        presetButtons.forEach((btn) => {
            const isActive = btn.dataset.kb === String(value);
            btn.classList.toggle('border-primary', isActive);
            btn.classList.toggle('bg-indigo-50', isActive);
            btn.classList.toggle('text-primary', isActive);
            btn.classList.toggle('border-slate-200', !isActive);
            btn.classList.toggle('bg-white', !isActive);
            btn.classList.toggle('text-slate-700', !isActive);
        });
    }

    presetButtons.forEach((btn) => {
        btn.addEventListener('click', () => {
            const val = btn.dataset.kb;
            setActivePreset(val);
            if (val === 'custom') {
                targetInput.focus();
                targetInput.select();
            } else {
                targetInput.value = val;
            }
        });
    });

    targetInput.addEventListener('input', () => {
        const val = targetInput.value.trim();
        if (['50', '100', '200', '500'].includes(val)) {
            setActivePreset(val);
        } else {
            setActivePreset('custom');
        }
    });

    function clearDownloadUrl() {
        if (currentBlobUrl) {
            window.URL.revokeObjectURL(currentBlobUrl);
            currentBlobUrl = null;
        }
    }

    function resetAll() {
        clearDownloadUrl();
        formFileInput.value = '';
        fileNameDisplay.textContent = '';
        fileSizeDisplay.textContent = '';
        compressForm.classList.add('hidden');
        resultCard.classList.add('hidden');
        uploadZone.classList.remove('hidden');
    }

    function triggerDownload() {
        if (!currentBlobUrl) return;
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = currentBlobUrl;
        a.download = currentDownloadName;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    }

    window.setupDropzone('compress-upload-zone', 'compress-file-input', (files) => {
        const file = files[0];
        if (file && (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'))) {
            clearDownloadUrl();
            const dt = new DataTransfer();
            dt.items.add(file);
            formFileInput.files = dt.files;

            fileNameDisplay.textContent = file.name;
            fileSizeDisplay.textContent = `Original size: ${formatBytes(file.size)}`;
            uploadZone.classList.add('hidden');
            resultCard.classList.add('hidden');
            compressForm.classList.remove('hidden');
        } else {
            window.showToast?.('Please upload a valid PDF file.', 'error');
        }
    });

    removeBtn.addEventListener('click', resetAll);
    anotherBtn.addEventListener('click', resetAll);
    downloadBtn.addEventListener('click', triggerDownload);

    compressForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!formFileInput.files.length) {
            window.showToast?.('Please select a PDF file first.', 'error');
            return;
        }

        const targetKb = parseInt(targetInput.value, 10);
        if (!Number.isFinite(targetKb) || targetKb < 10) {
            window.showToast?.('Enter a target size of at least 10 KB.', 'error');
            return;
        }

        submitBtn.disabled = true;
        btnText.textContent = 'Compressing...';
        spinner.classList.remove('hidden');

        try {
            const formData = new FormData(compressForm);
            const response = await fetch('/api/compress-pdf', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                let errMsg = `Compression failed (HTTP ${response.status})`;
                try {
                    const data = await response.json();
                    if (data.error) errMsg = data.error;
                } catch {
                    // Non-JSON proxy error
                }
                throw new Error(errMsg);
            }

            const blob = await response.blob();
            const origSize = parseInt(response.headers.get('X-Original-Size') || '0', 10) || formFileInput.files[0].size;
            const newSize = parseInt(response.headers.get('X-Compressed-Size') || '0', 10) || blob.size;
            const targetMet = response.headers.get('X-Target-Met') === 'true';
            const compressNote = response.headers.get('X-Compress-Note') || '';

            const cd = response.headers.get('Content-Disposition') || '';
            const match = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(cd);
            currentDownloadName = (match && match[1])
                ? match[1].replace(/['"]/g, '')
                : `compressed_${targetKb}kb.pdf`;

            clearDownloadUrl();
            currentBlobUrl = window.URL.createObjectURL(blob);

            const savedPct = origSize > 0 ? Math.max(0, Math.round(((origSize - newSize) / origSize) * 100)) : 0;
            origSizeEl.textContent = formatBytes(origSize);
            newSizeEl.textContent = formatBytes(newSize);
            savedPctEl.textContent = `-${savedPct}%`;

            if (targetMet) {
                statusBadge.className = 'inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold mb-2 bg-emerald-50 text-emerald-700 border border-emerald-200';
                statusBadge.textContent = `Target ${targetKb} KB Met`;
                resultNote.textContent = `Your PDF is now ${formatBytes(newSize)} with crisp quality, ready to upload anywhere.`;
            } else if (compressNote === 'text-preserved') {
                statusBadge.className = 'inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold mb-2 bg-blue-50 text-blue-700 border border-blue-200';
                statusBadge.textContent = `Sharp Text Preserved`;
                resultNote.textContent = `Compressed losslessly to ${formatBytes(newSize)} without blurring your text. To reach ${targetKb} KB on a long text PDF, split out only needed pages first.`;
            } else {
                statusBadge.className = 'inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold mb-2 bg-amber-50 text-amber-700 border border-amber-200';
                statusBadge.textContent = `Smallest Readable Size`;
                resultNote.textContent = `Reached ${formatBytes(newSize)} (closest readable size to ${targetKb} KB). For multi-page PDFs, try splitting pages first.`;
            }

            compressForm.classList.add('hidden');
            resultCard.classList.remove('hidden');
            triggerDownload();
            window.showToast?.('PDF compressed successfully!', 'success');
        } catch (err) {
            window.showToast?.(err.message || 'Compression failed.', 'error');
        } finally {
            submitBtn.disabled = false;
            btnText.textContent = 'Compress PDF';
            spinner.classList.add('hidden');
        }
    });
});
