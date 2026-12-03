/**
 * ========================================
 * CyberDev Theme - Docs Page Logic
 * 内页逻辑：锚点高亮 · 阅读时间估算 · 外部链接处理
 * ========================================
 */

(function () {
    'use strict';

    // 避免重复初始化
    if (window.__cyberDocsInitialized) return;
    window.__cyberDocsInitialized = true;

    // ========================================
    // 配置
    // ========================================
    const CONFIG = {
        readingSpeed: 265,            // 每分钟阅读字数（中文约 300-500）
        readingTimeSelector: '#reading-time',
        contentSelector: '.md-content',
        externalLinkClass: 'external-link',
        highlightDuration: 2000,
    };

    // ========================================
    // 计算并显示阅读时间
    // ========================================
    function estimateReadingTime() {
        const timeEl = document.querySelector(CONFIG.readingTimeSelector);
        if (!timeEl) return;

        const content = document.querySelector(CONFIG.contentSelector);
        if (!content) return;

        const text = content.textContent || content.innerText || '';
        const charCount = text.replace(/\s+/g, '').length;
        const minutes = Math.max(1, Math.ceil(charCount / CONFIG.readingSpeed));

        timeEl.textContent = `⏱️ ${minutes} 分钟阅读`;
        timeEl.setAttribute('title', `约 ${charCount} 字`);
    }

    // ========================================
    // 外部链接处理：添加图标 + 新窗口打开
    // ========================================
    function faviconUrl(href) {
        try {
            const url = new URL(href);
            if (url.protocol !== 'http:' && url.protocol !== 'https:') return '';
            // 直接取目标站点的 /favicon.ico，不经过第三方服务
            return url.origin + '/favicon.ico';
        } catch (err) {
            return '';
        }
    }

    function enhanceExternalLinks() {
        const content = document.querySelector(CONFIG.contentSelector);
        if (!content) return;

        const links = content.querySelectorAll('a[href^="http"]');
        links.forEach(link => {
            // 排除本站链接
            if (link.href.includes(window.location.hostname)) return;

            link.classList.add(CONFIG.externalLinkClass);
            link.setAttribute('target', '_blank');
            link.setAttribute('rel', 'noopener noreferrer');

            if (link.querySelector('.external-icon')) return;

            // 目标站点的 favicon；取不到就退回一个小箭头
            const makeArrow = () => {
                const arrow = document.createElement('span');
                arrow.className = 'external-icon external-icon--fallback';
                arrow.textContent = '↗';
                return arrow;
            };

            const src = faviconUrl(link.href);
            if (!src) {
                link.appendChild(makeArrow());
                return;
            }

            const icon = document.createElement('img');
            icon.className = 'external-icon';
            icon.alt = '';
            icon.width = 14;
            icon.height = 14;
            icon.decoding = 'async';
            icon.referrerPolicy = 'no-referrer';
            icon.style.opacity = '0';      // 加载成功前不露破图标

            let settled = false;
            const useFallback = () => {
                if (settled) return;
                settled = true;
                icon.replaceWith(makeArrow());
            };

            icon.addEventListener('load', () => {
                settled = true;
                icon.style.opacity = '';
            });
            icon.addEventListener('error', useFallback);
            setTimeout(() => { if (!settled) useFallback(); }, 3500);

            icon.src = src;
            link.appendChild(icon);
        });
    }

    // ========================================
    // 锚点跳转高亮（与 preview 版兼容）
    // ========================================
    function handleAnchorHighlight() {
        const hash = window.location.hash;
        if (!hash) return;

        // hash 里可能有中文 / 数字开头的 id，直接 querySelector 会抛错
        let target = null;
        try {
            target = document.querySelector(hash);
        } catch (err) {
            return;
        }
        if (!target) return;

        // 滚动交给 Material（配合 CSS 的 scroll-padding-top）；
        // 这里只做一次短暂高亮，避免两套代码抢着滚、点目录时跳两下。
        target.style.transition = 'background 0.3s ease, box-shadow 0.3s ease';
        target.style.background = 'var(--accent-soft)';
        target.style.boxShadow = '0 0 0 4px var(--accent-soft)';
        target.style.borderRadius = 'var(--radius-sm)';

        setTimeout(() => {
            target.style.background = '';
            target.style.boxShadow = '';
            target.style.borderRadius = '';
        }, CONFIG.highlightDuration);
    }

    // ========================================
    // 键盘快捷键
    // ========================================
    function initKeyboardShortcuts() {
        document.addEventListener('keydown', function (e) {
            // Ctrl/Cmd + Shift + T: 回到顶部
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'T') {
                e.preventDefault();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }

            // Ctrl/Cmd + Shift + B: 回到底部
            if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'B') {
                e.preventDefault();
                window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
            }
        });
    }

    // ========================================
    // 初始化
    // ========================================
    function init() {
        estimateReadingTime();
        enhanceExternalLinks();
        handleAnchorHighlight();
        initKeyboardShortcuts();

        // 监听 hash 变化
        window.addEventListener('hashchange', handleAnchorHighlight);

        // 监听 MkDocs 页面切换
        if (typeof document$ !== 'undefined') {
            document$.subscribe(() => {
                setTimeout(() => {
                    estimateReadingTime();
                    enhanceExternalLinks();
                    handleAnchorHighlight();
                }, 200);
            });
        }
    }

    // 等待 DOM 就绪
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // ========================================
    // 暴露 API
    // ========================================
    window.CyberDocs = {
        estimateReadingTime,
        enhanceExternalLinks,
    };
})();