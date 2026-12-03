/**
 * ========================================
 * 移动端本页目录 Mobile TOC
 * ========================================
 *
 * Material 在 <76.25em 会把右侧目录整个 display:none，长笔记在手机上
 * 没法跳标题。这里从现成的 .md-nav--secondary 克隆一份，做成底部弹层。
 */

(function () {
    'use strict';

    if (window.__tocMobileBooted) return;
    window.__tocMobileBooted = true;

    var sheet = null;
    var body = null;
    var lastFocus = null;

    function close() {
        if (!sheet || sheet.hidden) return;
        sheet.hidden = true;
        document.documentElement.classList.remove('toc-sheet-open');
        if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    function open(trigger) {
        if (!sheet) return;
        lastFocus = trigger || document.activeElement;

        body.textContent = '';
        var links = document.querySelectorAll('.md-nav--secondary .md-nav__link');
        Array.prototype.forEach.call(links, function (link) {
            var href = link.getAttribute('href');
            if (!href) return;

            var text = link.textContent.replace(/\s+/g, ' ').trim();
            if (!text) return;

            var depth = 0;
            var node = link.parentElement;
            while (node && !node.classList.contains('md-nav--secondary')) {
                if (node.classList.contains('md-nav__item')) depth += 1;
                node = node.parentElement;
            }

            var a = document.createElement('a');
            a.className = 'toc-sheet__link';
            a.href = href;
            a.textContent = text;
            a.style.setProperty('--toc-depth', Math.max(0, depth - 1));
            a.addEventListener('click', function () { close(); });
            body.appendChild(a);
        });

        sheet.hidden = false;
        document.documentElement.classList.add('toc-sheet-open');
        var first = body.querySelector('.toc-sheet__link');
        if (first) first.focus({ preventScroll: true });
    }

    function build() {
        sheet = document.createElement('div');
        sheet.className = 'toc-sheet';
        sheet.hidden = true;
        sheet.innerHTML =
            '<div class="toc-sheet__backdrop" data-toc-close></div>' +
            '<div class="toc-sheet__panel" role="dialog" aria-modal="true" aria-label="本页目录">' +
            '<div class="toc-sheet__head"><span>本页目录</span>' +
            '<button type="button" class="toc-sheet__close" data-toc-close aria-label="关闭目录">×</button></div>' +
            '<div class="toc-sheet__body" data-toc-body></div>' +
            '</div>';

        document.body.appendChild(sheet);
        body = sheet.querySelector('[data-toc-body]');

        sheet.querySelectorAll('[data-toc-close]').forEach(function (el) {
            el.addEventListener('click', close);
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') close();
        });
    }

    function init() {
        var button = document.querySelector('[data-toc-toggle]');
        if (!button) return;

        build();
        button.addEventListener('click', function () { open(button); });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
