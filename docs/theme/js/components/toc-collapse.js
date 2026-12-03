/**
 * 右侧目录：默认收起子级，只自动展开当前所在路径。
 */
(function () {
    'use strict';

    if (window.__tocCollapseBooted) return;
    window.__tocCollapseBooted = true;

    function hasChildNav(li) {
        for (var i = 0; i < li.children.length; i++) {
            var child = li.children[i];
            if (child.tagName === 'NAV' && child.classList.contains('md-nav')) return true;
        }
        return false;
    }

    function syncOne(root) {
        var toc = root.querySelector('[data-md-component="toc"]');
        if (!toc) return;

        root.querySelectorAll('.is-toc-open').forEach(function (el) {
            el.classList.remove('is-toc-open');
        });

        var active = toc.querySelector('.md-nav__link--active');
        if (!active) return;

        var li = active.closest('li.md-nav__item');
        while (li && root.contains(li)) {
            if (hasChildNav(li)) li.classList.add('is-toc-open');
            var parent = li.parentElement;
            li = parent ? parent.closest('li.md-nav__item') : null;
        }
    }

    function syncAll() {
        document.querySelectorAll('.md-nav--secondary').forEach(syncOne);
    }

    function boot() {
        syncAll();
        document.querySelectorAll('.md-nav--secondary [data-md-component="toc"]').forEach(function (toc) {
            var pending = false;
            var observer = new MutationObserver(function () {
                if (pending) return;
                pending = true;
                requestAnimationFrame(function () {
                    pending = false;
                    syncAll();
                });
            });
            observer.observe(toc, {
                subtree: true,
                attributes: true,
                attributeFilter: ['class']
            });
        });
        window.setTimeout(syncAll, 80);
        window.setTimeout(syncAll, 350);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }
})();
