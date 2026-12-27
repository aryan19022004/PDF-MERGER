document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('idcard-form');
    const submitBtn = document.getElementById('idcard-submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const spinner = submitBtn.querySelector('.spinner');

    const layoutSelect = document.getElementById('id-layout');
    const sizeSelect = document.getElementById('id-size');
    const titleInput = document.getElementById('id-title');
    const optBorder = document.getElementById('opt-border');
    const optLabels = document.getElementById('opt-labels');
    const optGray = document.getElementById('opt-gray');

    const previewTitle = document.getElementById('preview-title-text');
    const previewWrap = document.getElementById('preview-cards-wrap');
    const frontSlot = document.getElementById('a4-front-slot');
    const backSlot = document.getElementById('a4-back-slot');

    const state = {
        front: { file: null, url: null, rotate: 0, isPdf: false },
        back: { file: null, url: null, rotate: 0, isPdf: false },
    };

    function bindSide(side) {
        const input = document.getElementById(`${side}-file-input`);
        const placeholder = document.getElementById(`${side}-placeholder`);
        const preview = document.getElementById(`${side}-preview`);
        const pdfBadge = document.getElementById(`${side}-pdf-badge`);
        const actions = document.getElementById(`${side}-actions`);
        const rotateBtn = document.getElementById(`${side}-rotate-btn`);
        const clearBtn = document.getElementById(`${side}-clear-btn`);

        input.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (!file) return;
            if (state[side].url) URL.revokeObjectURL(state[side].url);
            state[side].file = file;
            state[side].rotate = 0;
            state[side].isPdf = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');

            placeholder.classList.add('hidden');
            actions.classList.remove('hidden');
            if (state[side].isPdf) {
                state[side].url = null;
                preview.classList.add('hidden');
                pdfBadge.textContent = `PDF: ${file.name}`;
                pdfBadge.classList.remove('hidden');
            } else {
                state[side].url = URL.createObjectURL(file);
                pdfBadge.classList.add('hidden');
                preview.src = state[side].url;
                preview.style.transform = 'rotate(0deg)';
                preview.classList.remove('hidden');
            }
            updateA4Preview();
        });

        rotateBtn.addEventListener('click', () => {
            state[side].rotate = (state[side].rotate + 90) % 360;
            preview.style.transform = `rotate(${state[side].rotate}deg)`;
            updateA4Preview();
        });

        clearBtn.addEventListener('click', () => {
            if (state[side].url) URL.revokeObjectURL(state[side].url);
            state[side] = { file: null, url: null, rotate: 0, isPdf: false };
            input.value = '';
            preview.src = '';
            preview.classList.add('hidden');
            pdfBadge.classList.add('hidden');
            actions.classList.add('hidden');
            placeholder.classList.remove('hidden');
            updateA4Preview();
        });
    }

    function renderSlot(slotEl, sideState, fallbackLabel) {
        slotEl.innerHTML = '';
        slotEl.classList.toggle('border-dashed', optBorder.checked);
        slotEl.classList.toggle('border-slate-400', optBorder.checked);
        slotEl.classList.toggle('border-transparent', !optBorder.checked);

        if (sideState.file && !sideState.isPdf && sideState.url) {
            const img = document.createElement('img');
            img.src = sideState.url;
            img.alt = fallbackLabel;
            img.className = 'max-w-full max-h-full object-contain';
            img.style.transform = `rotate(${sideState.rotate}deg)`;
            img.style.filter = optGray.checked ? 'grayscale(100%)' : 'none';
            slotEl.appendChild(img);
        } else if (sideState.file && sideState.isPdf) {
            const span = document.createElement('span');
            span.className = 'text-[10px] font-bold text-primary text-center px-1 break-all';
            span.textContent = sideState.file.name;
            slotEl.appendChild(span);
        } else {
            const span = document.createElement('span');
            span.className = 'text-[10px] text-slate-400 font-medium';
            span.textContent = fallbackLabel;
            slotEl.appendChild(span);
        }
    }

    function updateA4Preview() {
        const title = titleInput.value.trim();
        if (title) {
            previewTitle.textContent = title;
            previewTitle.classList.remove('hidden');
        } else {
            previewTitle.classList.add('hidden');
        }

        const isHoriz = layoutSelect.value === 'horizontal';
        previewWrap.classList.toggle('flex-row', isHoriz);
        previewWrap.classList.toggle('flex-col', !isHoriz);
        previewWrap.classList.toggle('gap-2', isHoriz);
        previewWrap.classList.toggle('gap-4', !isHoriz);

        document.querySelectorAll('.preview-label').forEach((el) => {
            el.classList.toggle('hidden', !optLabels.checked);
        });

        let widthClass = 'w-[78%]';
        if (isHoriz) {
            widthClass = sizeSelect.value === 'standard' ? 'w-[84%]' : 'w-[96%]';
        } else if (sizeSelect.value === 'standard') {
            widthClass = 'w-[56%]';
        } else if (sizeSelect.value === 'fit') {
            widthClass = 'w-[92%]';
        }

        [frontSlot, backSlot].forEach((slot) => {
            slot.classList.remove('w-[56%]', 'w-[78%]', 'w-[84%]', 'w-[92%]', 'w-[96%]');
            slot.classList.add(widthClass);
        });

        renderSlot(frontSlot, state.front, 'Front Card');
        renderSlot(backSlot, state.back, 'Back Card');
    }

    bindSide('front');
    bindSide('back');
    [layoutSelect, sizeSelect, optBorder, optLabels, optGray].forEach((el) => el.addEventListener('change', updateA4Preview));
    titleInput.addEventListener('input', updateA4Preview);
    updateA4Preview();

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!state.front.file) {
            window.showToast?.('Please upload the front side of your ID card.', 'error');
            return;
        }

        submitBtn.disabled = true;
        btnText.textContent = 'Generating A4 PDF...';
        spinner.classList.remove('hidden');

        try {
            const fd = new FormData();
            fd.append('front_file', state.front.file);
            fd.append('front_rotate', String(state.front.rotate));
            if (state.back.file) {
                fd.append('back_file', state.back.file);
                fd.append('back_rotate', String(state.back.rotate));
            }
            fd.append('layout', layoutSelect.value);
            fd.append('card_size', sizeSelect.value);
            fd.append('title', titleInput.value.trim());
            fd.append('add_border', optBorder.checked ? 'true' : 'false');
            fd.append('add_labels', optLabels.checked ? 'true' : 'false');
            fd.append('grayscale', optGray.checked ? 'true' : 'false');

            const res = await fetch('/api/id-card-to-pdf', { method: 'POST', body: fd });
            if (!res.ok) {
                let errMsg = `Failed (HTTP ${res.status})`;
                try {
                    const data = await res.json();
                    if (data.error) errMsg = data.error;
                } catch {}
                throw new Error(errMsg);
            }

            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = 'id_card_a4.pdf';
            document.body.appendChild(a);
            a.click();
            URL.revokeObjectURL(url);
            document.body.removeChild(a);
            window.showToast?.('A4 ID Card PDF downloaded!', 'success');
        } catch (err) {
            window.showToast?.(err.message || 'Generation failed.', 'error');
        } finally {
            submitBtn.disabled = false;
            btnText.innerHTML = '<i class="fa-solid fa-file-pdf mr-1"></i> Generate Single A4 PDF';
            spinner.classList.add('hidden');
        }
    });
});
