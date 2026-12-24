document.addEventListener('DOMContentLoaded', () => {
    const uploadZone = document.getElementById('conv-upload-zone');
    const convForm = document.getElementById('conv-form');
    const formFileInput = document.getElementById('conv-form-file');
    const fileListDisplay = document.getElementById('conv-file-list');
    
    const submitBtn = document.getElementById('conv-submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const spinner = submitBtn.querySelector('.spinner');

    let selectedFiles = [];

    window.setupDropzone('conv-upload-zone', 'conv-file-input', (files) => {
        const acceptExts = document.getElementById('conv-file-input').accept.split(',');
        
        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            const ext = '.' + file.name.split('.').pop().toLowerCase();
            const isValid = acceptExts.some(a => a.trim() === ext || a.trim() === file.type);
            
            if (isValid || acceptExts.includes('*/*') || acceptExts.includes('')) {
                selectedFiles.push(file);
            } else {
                window.showToast?.(`Skipped ${file.name} - Unsupported format.`, 'error');
            }
        }
        
        updateFileList();
        
        if (selectedFiles.length > 0) {
            uploadZone.classList.add('hidden');
            convForm.classList.remove('hidden');
        }
    });

    // Add more files button inside the form
    const addMoreBtn = document.getElementById('add-more-files-btn');
    if (addMoreBtn) {
        addMoreBtn.addEventListener('click', () => {
            document.getElementById('conv-file-input').click();
        });
    }

    function updateFileList() {
        fileListDisplay.innerHTML = '';
        const dt = new DataTransfer();
        
        selectedFiles.forEach((file, index) => {
            dt.items.add(file);
            
            const div = document.createElement('div');
            div.className = 'file-item';

            const infoDiv = document.createElement('div');
            infoDiv.className = 'file-item-info';
            const fileIcon = document.createElement('i');
            fileIcon.className = 'fa-solid fa-file';
            const nameSpan = document.createElement('span');
            nameSpan.textContent = file.name;
            infoDiv.appendChild(fileIcon);
            infoDiv.appendChild(nameSpan);

            const removeBtn = document.createElement('button');
            removeBtn.type = 'button';
            removeBtn.className = 'btn-icon remove-file-btn';
            removeBtn.dataset.index = String(index);
            const trashIcon = document.createElement('i');
            trashIcon.className = 'fa-solid fa-trash text-error';
            removeBtn.appendChild(trashIcon);

            div.appendChild(infoDiv);
            div.appendChild(removeBtn);
            fileListDisplay.appendChild(div);
        });
        
        formFileInput.files = dt.files;
        
        document.querySelectorAll('.remove-file-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const idx = parseInt(e.currentTarget.dataset.index);
                selectedFiles.splice(idx, 1);
                updateFileList();
                if (selectedFiles.length === 0) {
                    convForm.classList.add('hidden');
                    uploadZone.classList.remove('hidden');
                }
            });
        });
    }

    convForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (selectedFiles.length === 0) {
            window.showToast?.('Please select files to convert.', 'error');
            return;
        }

        submitBtn.disabled = true;
        btnText.textContent = 'Processing...';
        spinner.classList.remove('hidden');

        try {
            const formData = new FormData(convForm);
            const actionUrl = convForm.action;
            
            const response = await fetch(actionUrl, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                let errMsg = `Conversion failed (HTTP ${response.status})`;
                try {
                    const data = await response.json();
                    if (data.error) errMsg = data.error;
                } catch {
                    // Non-JSON error body (e.g., proxy 502/413 HTML)
                }
                throw new Error(errMsg);
            }

            const blob = await response.blob();
            const contentDisposition = response.headers.get('Content-Disposition');
            let filename = 'converted_files.zip'; 
            if (contentDisposition && contentDisposition.indexOf('attachment') !== -1) {
                const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                const matches = filenameRegex.exec(contentDisposition);
                if (matches != null && matches[1]) { 
                    filename = matches[1].replace(/['"]/g, '');
                }
            }

            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            window.showToast?.('Successfully converted!', 'success');

        } catch (error) {
            console.error('Error:', error);
            window.showToast?.(error.message, 'error');
        } finally {
            submitBtn.disabled = false;
            btnText.textContent = 'Convert Files';
            spinner.classList.add('hidden');
        }
    });
});
