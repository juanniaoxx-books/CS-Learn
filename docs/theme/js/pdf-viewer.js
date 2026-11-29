/**
 * ========================================
 * PDF 内嵌阅读器
 * 按需加载 pdf.js，点击 .pdf 链接时弹出阅读层
 * ========================================
 */

(function () {
    'use strict';

    if (window.__pdfViewerBooted) return;
    window.__pdfViewerBooted = true;

    var PDFJS_URL = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.min.js';
    var loadingPromise = null;

    var overlay = null;
    var canvas = null;
    var pageInput = null;
    var currentDoc = null;
    var currentPage = 1;
    var totalPages = 0;
    var scale = 1.4;

    /* ---------- 页码工具 ---------- */
    function clampPage(page, total) {
        page = parseInt(page, 10);
        if (isNaN(page)) page = 1;
        if (!total) return 1;
        return Math.min(Math.max(1, page), total);
    }

    // 支持标准 PDF 片段：#page=3 / #page=3&zoom=...
    function pageFromUrl(url) {
        var hash = url.split('#')[1] || '';
        var match = /(?:^|&)page=(\d+)/i.exec(hash);
        return match ? parseInt(match[1], 10) : null;
    }

    function stripHash(url) {
        var index = url.indexOf('#');
        return index === -1 ? url : url.slice(0, index);
    }

    function ensurePdfJs() {
        if (window.pdfjsLib) return Promise.resolve();
        if (loadingPromise) return loadingPromise;

        loadingPromise = new Promise(function (resolve, reject) {
            var script = document.createElement('script');
            script.src = PDFJS_URL;
            script.onload = resolve;
            script.onerror = function () { reject(new Error('pdf.js 加载失败')); };
            document.head.appendChild(script);
        });

        return loadingPromise;
    }

    function buildOverlay() {
        overlay = document.createElement('div');
        overlay.className = 'pdf-viewer-container';
        overlay.innerHTML =
            '<div class="pdf-stage"><canvas class="pdf-canvas"></canvas></div>' +
            '<div class="pdf-controls">' +
                '<button class="pdf-prev" type="button">上一页</button>' +
                '<span class="pdf-page-info">第 <input class="pdf-page-input" type="number" min="1" value="1" aria-label="页码" inputmode="numeric"> / <span class="pdf-total-pages">0</span> 页</span>' +
                '<button class="pdf-next" type="button">下一页</button>' +
                '<button class="pdf-close" type="button" aria-label="关闭">✕</button>' +
            '</div>';

        document.body.appendChild(overlay);
        canvas = overlay.querySelector('.pdf-canvas');
        pageInput = overlay.querySelector('.pdf-page-input');

        function goToPage(value) {
            if (!totalPages) return;
            currentPage = clampPage(value, totalPages);
            paint();
        }

        pageInput.addEventListener('change', function () {
            goToPage(pageInput.value);
        });

        pageInput.addEventListener('keydown', function (e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                goToPage(pageInput.value);
                pageInput.blur();
            }
        });

        overlay.querySelector('.pdf-prev').addEventListener('click', function () {
            if (currentPage > 1) { currentPage--; paint(); }
        });

        overlay.querySelector('.pdf-next').addEventListener('click', function () {
            if (currentPage < totalPages) { currentPage++; paint(); }
        });

        overlay.querySelector('.pdf-close').addEventListener('click', close);

        overlay.addEventListener('click', function (e) {
            if (e.target === overlay) close();
        });

        document.addEventListener('keydown', function (e) {
            if (!overlay.classList.contains('show')) return;
            if (e.key === 'Escape') { close(); return; }

            // 在页码输入框里按方向键是移动光标/加减数字，不要翻页
            var tag = (e.target && e.target.tagName) || '';
            if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

            if (e.key === 'ArrowLeft' && currentPage > 1) { currentPage--; paint(); }
            if (e.key === 'ArrowRight' && currentPage < totalPages) { currentPage++; paint(); }
        });

    }

    function close() {
        if (!overlay) return;
        overlay.classList.remove('show');
        document.body.style.overflow = '';
    }

    function paint() {
        if (!currentDoc) return;
        currentPage = clampPage(currentPage, totalPages);

        currentDoc.getPage(currentPage).then(function (page) {
            var viewport = page.getViewport({ scale: scale });
            var ratio = Math.min(window.devicePixelRatio || 1, 2);

            canvas.width = viewport.width * ratio;
            canvas.height = viewport.height * ratio;
            canvas.style.width = viewport.width + 'px';
            canvas.style.height = viewport.height + 'px';

            var ctx = canvas.getContext('2d');
            ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

            page.render({ canvasContext: ctx, viewport: viewport });

            if (pageInput) {
                pageInput.value = currentPage;
                pageInput.max = totalPages;
            }
            overlay.querySelector('.pdf-total-pages').textContent = totalPages;
            overlay.querySelector('.pdf-prev').disabled = currentPage <= 1;
            overlay.querySelector('.pdf-next').disabled = currentPage >= totalPages;
        });
    }

    function showStageError(message) {
        if (!overlay) return;
        var stage = overlay.querySelector('.pdf-stage');
        var old = stage.querySelector('.pdf-error');
        if (old) old.remove();

        var error = document.createElement('div');
        error.className = 'pdf-error';
        error.textContent = message;
        stage.appendChild(error);
    }

    function open(url, requestedPage) {
        var src = stripHash(url);
        var page = requestedPage != null ? requestedPage : pageFromUrl(url);
        if (page == null) page = 1;

        ensurePdfJs().then(function () {
            if (!overlay) buildOverlay();
            overlay.classList.add('show');
            document.body.style.overflow = 'hidden';

            var oldError = overlay.querySelector('.pdf-error');
            if (oldError) oldError.remove();

            if (currentDoc && currentDoc.__src === src) {
                currentPage = clampPage(page, totalPages);
                paint();
                return;
            }

            overlay.querySelector('.pdf-total-pages').textContent = '…';

            window.pdfjsLib.getDocument(src).promise.then(function (doc) {
                doc.__src = src;
                currentDoc = doc;
                totalPages = doc.numPages;
                currentPage = clampPage(page, totalPages);
                paint();
            }).catch(function () {
                showStageError('这个 PDF 没能加载出来，检查一下文件路径或网络。');
            });
        }).catch(function () {
            showStageError('pdf.js 加载失败，请检查网络。');
        });
    }

    function bind() {
        document.querySelectorAll('a[href]').forEach(function (link) {
            if (link.dataset.pdfBound) return;

            var target;
            try {
                target = new URL(link.href, window.location.href);
            } catch (e) {
                return;
            }
            if (!/\.pdf$/i.test(target.pathname)) return;

            // 跨域 PDF（如 CMU 课程官网）没有 CORS 头，pdf.js 取不到；
            // 交给浏览器原生打开，#page=N 一样有效。
            if (target.origin !== window.location.origin) return;

            link.dataset.pdfBound = '1';
            link.addEventListener('click', function (e) {
                // 允许按住修饰键时走浏览器默认行为（此时 PDF 会由浏览器直接打开）
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
                e.preventDefault();

                var explicitPage = parseInt(link.dataset.pdfPage, 10);
                open(link.href, isNaN(explicitPage) ? null : explicitPage);
            });
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', bind);
    } else {
        bind();
    }
})();
