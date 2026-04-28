document.addEventListener('DOMContentLoaded', () => {
    // 1. Gallery Image Switcher
    const mainImg = document.getElementById('main-img');
    const thumbs = document.querySelectorAll('.thumb');
    
    thumbs.forEach(thumb => {
        thumb.addEventListener('mouseenter', () => {
            const newSrc = thumb.querySelector('img').src;
            mainImg.src = newSrc;
            
            // Highlight active thumb
            thumbs.forEach(t => t.classList.remove('active'));
            thumb.classList.add('active');
        });
    });

    // 2. Show Phone Number
    const showPhoneBtn = document.getElementById('show-phone-btn');
    if (showPhoneBtn) {
        showPhoneBtn.addEventListener('click', () => {
            const phoneNumber = showPhoneBtn.getAttribute('data-phone');
            showPhoneBtn.textContent = phoneNumber;
            showPhoneBtn.classList.remove('btn-primary');
            showPhoneBtn.classList.add('btn-outline');
            showPhoneBtn.style.cursor = 'default';
        });
    }

    // 3. Image Upload Preview (Local Client-side only)
    const imageInput = document.getElementById('image-input');
    const previewContainer = document.getElementById('image-preview');
    
    if (imageInput && previewContainer) {
        imageInput.addEventListener('change', (e) => {
            previewContainer.innerHTML = '';
            const files = e.target.files;
            
            Array.from(files).forEach(file => {
                const reader = new FileReader();
                reader.onload = (re) => {
                    const img = document.createElement('img');
                    img.src = re.target.result;
                    img.style.width = '100px';
                    img.style.height = '100px';
                    img.style.objectFit = 'cover';
                    img.style.borderRadius = '8px';
                    img.style.marginRight = '10px';
                    img.style.border = '1px solid #30363d';
                    previewContainer.appendChild(img);
                };
                reader.readAsDataURL(file);
            });
        });
    }

    // 4. Auto-hide flash messages
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            setTimeout(() => flash.remove(), 300);
        }, 3000);
    });
});
