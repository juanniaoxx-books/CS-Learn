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
    var currentDoc = null;
    var currentPage = 1;
    var totalPages = 0;
    var scale = 1.4;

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
                '<span class="pdf-page-info"><span class="pdf-current-page">1</span> / <span class="pdf-total-pages">0</span></span>' +
                '<button class="pdf-next" type="button">下一页</button>' +
                '<button class="pdf-close" type="button" aria-label="关闭">✕</button>' +
            '</div>';

        document.body.appendChild(overlay);
        canvas = overlay.querySelector('.pdf-canvas');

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
            if (e.key === 'Escape') close();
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

            overlay.querySelector('.pdf-current-page').textContent = currentPage;
            overlay.querySelector('.pdf-total-pages').textContent = totalPages;
            overlay.querySelector('.pdf-prev').disabled = currentPage <= 1;
            overlay.querySelector('.pdf-next').disabled = currentPage >= totalPages;
        });
    }

    function open(url) {
        ensurePdfJs().then(function () {
            if (!overlay) buildOverlay();
            overlay.classList.add('show');
            document.body.style.overflow = 'hidden';

            if (currentDoc && currentDoc.__src === url) {
                paint();
                return;
            }

            overlay.querySelector('.pdf-total-pages').textContent = '…';

            window.pdfjsLib.getDocument(url).promise.then(function (doc) {
                doc.__src = url;
                currentDoc = doc;
                totalPages = doc.numPages;
                currentPage = 1;
                paint();
            }).catch(function () {
                overlay.querySelector('.pdf-stage').innerHTML =
                    '<div class="pdf-error">这个 PDF 没能加载出来，检查一下文件路径或网络。</div>';
            });
        }).catch(function () {
            var stage = overlay && overlay.querySelector('.pdf-stage');
            if (stage) stage.innerHTML = '<div class="pdf-error">pdf.js 加载失败，请检查网络。</div>';
        });
    }

    function bind() {
        document.querySelectorAll('a[href$=".pdf"]').forEach(function (link) {
            if (link.dataset.pdfBound) return;
            link.dataset.pdfBound = '1';
            link.addEventListener('click', function (e) {
                // 允许按住修饰键时走浏览器默认行为
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
                e.preventDefault();
                open(link.href);
            });
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', bind);
    } else {
        bind();
    }
})();
