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
        // 画廊图片 + 正文里的普通图片都能点开看大图
        const images = document.querySelectorAll('.gallery-img-wrapper img, .md-typeset img');
        images.forEach(img => {
            if (img.dataset.lightboxBound === '1') return;
            if (img.classList.contains('no-lightbox')) return;
            if (img.classList.contains('twemoji') || img.classList.contains('emojione')) return;
            if (img.closest('a')) return;          // 包在链接里的图交给链接本身

            img.dataset.lightboxBound = '1';
            img.addEventListener('click', this.handleClick.bind(this));
            img.style.cursor = 'zoom-in';
        });
    }
    
    handleClick(e) {
        const img = e.currentTarget;
        const rect = img.getBoundingClientRect();
        const isSvg = /\.svg(\?|#|$)/i.test(img.currentSrc || img.src || '');

        // 图标、表情这类小图不弹层；SVG 是矢量图，不按固有像素判断
        if (rect.width < 60) return;
        if (!isSvg && img.naturalWidth && img.naturalWidth < 200) return;

        this.open(img);
    }
    
    open(imgElement) {
        const imgSrc = imgElement.src;
        const imgAlt = imgElement.alt || '';
        
        // 获取卡片中的标题 / 正文图片的图注
        const card = imgElement.closest('.gallery-scroll-item');
        const figure = imgElement.closest('figure');
        let title = imgAlt;
        if (card) {
            const titleEl = card.querySelector('.gallery-title');
            if (titleEl) title = titleEl.innerText;
        } else if (figure) {
            const caption = figure.querySelector('figcaption');
            if (caption) title = caption.innerText.trim();
        }
        
        this.lightboxImg.src = imgSrc;
        this.lightboxInfo.textContent = title;

        // SVG 往往是窄的矢量图，按固有尺寸显示会很小；放大到可读宽度
        const isSvg = /\.svg(\?|#|$)/i.test(imgSrc);
        this.lightboxImg.style.width = isSvg ? 'min(80vw, 1000px)' : '';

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
                this.lightboxImg.style.width = '';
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