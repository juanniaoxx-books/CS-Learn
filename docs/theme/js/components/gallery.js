/**
 * 画廊 Lightbox 组件
 * 类似 macOS 空格预览效果
 */

class GalleryLightbox {
    constructor() {
        this.lightbox = null;
        this.lightboxImg = null;
        this.lightboxInfo = null;
        this.closeBtn = null;
        this.isActive = false;
        
        this.init();
    }
    
    init() {
        // 创建 Lightbox DOM 元素
        this.createLightboxDOM();
        
        // 绑定事件
        this.bindEvents();
        
        // 绑定画廊图片
        this.bindGalleryImages();
        
        // 监听动态添加的内容
        this.observeDOMChanges();
    }
    
    createLightboxDOM() {
        // 检查是否已存在
        if (document.getElementById('gallery-lightbox')) return;
        
        const lightboxHTML = `
            <div id="gallery-lightbox" class="lightbox">
                <div class="lightbox-content">
                    <img id="lightbox-img" class="lightbox-img" src="" alt="">
                    <div class="lightbox-close" id="lightbox-close">✕</div>
                    <div class="lightbox-info" id="lightbox-info"></div>
                    <div class="lightbox-hint">单击关闭 | ESC</div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', lightboxHTML);
        
        this.lightbox = document.getElementById('gallery-lightbox');
        this.lightboxImg = document.getElementById('lightbox-img');
        this.lightboxInfo = document.getElementById('lightbox-info');
        this.closeBtn = document.getElementById('lightbox-close');
    }
    
    bindEvents() {
        // 点击遮罩层关闭
        this.lightbox?.addEventListener('click', (e) => {
            if (e.target === this.lightbox) {
                this.close();
            }
        });
        
        // 点击关闭按钮
        this.closeBtn?.addEventListener('click', () => this.close());
        
        // ESC 键关闭
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.isActive) {
                this.close();
            }
        });
    }
    
    bindGalleryImages() {
        const images = document.querySelectorAll('.gallery-img-wrapper img');
        images.forEach(img => {
            img.removeEventListener('click', this.handleClick);
            img.addEventListener('click', this.handleClick.bind(this));
            img.style.cursor = 'pointer';
        });
    }
    
    handleClick(e) {
        const img = e.currentTarget;
        this.open(img);
    }
    
    open(imgElement) {
        const imgSrc = imgElement.src;
        const imgAlt = imgElement.alt || '';
        
        // 获取卡片中的标题
        const card = imgElement.closest('.gallery-scroll-item');
        let title = imgAlt;
        if (card) {
            const titleEl = card.querySelector('.gallery-title');
            if (titleEl) title = titleEl.innerText;
        }
        
        this.lightboxImg.src = imgSrc;
        this.lightboxInfo.textContent = title;
        this.lightbox.classList.add('active');
        this.isActive = true;
        
        // 防止页面滚动
        document.body.style.overflow = 'hidden';
    }
    
    close() {
        this.lightbox.classList.remove('active');
        this.isActive = false;
        document.body.style.overflow = '';
        
        // 延迟清空 src
        setTimeout(() => {
            if (!this.isActive && this.lightboxImg) {
                this.lightboxImg.src = '';
            }
        }, 300);
    }
    
    observeDOMChanges() {
        const observer = new MutationObserver(() => {
            this.bindGalleryImages();
        });
        
        observer.observe(document.body, { childList: true, subtree: true });
    }
}

// 初始化画廊（等待 DOM 加载完成）
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.galleryLightbox = new GalleryLightbox();
    });
} else {
    window.galleryLightbox = new GalleryLightbox();
}