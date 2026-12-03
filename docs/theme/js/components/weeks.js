/**
 * 周计划：一周一周左右切换
 */
(function () {
    'use strict';

    if (window.__weeksBooted) return;
    window.__weeksBooted = true;

    function init(root) {
        var tabs = Array.prototype.slice.call(root.querySelectorAll('[data-week-tab]'));
        var panels = Array.prototype.slice.call(root.querySelectorAll('[data-week-panel]'));
        var prev = root.querySelector('[data-week-prev]');
        var next = root.querySelector('[data-week-next]');
        var count = root.querySelector('[data-week-count]');
        if (!tabs.length || tabs.length !== panels.length) return;

        var current = 0;
        var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        function show(index, focus) {
            current = Math.max(0, Math.min(tabs.length - 1, index));

            tabs.forEach(function (tab, i) {
                var active = i === current;
                tab.classList.toggle('is-active', active);
                tab.setAttribute('aria-selected', active ? 'true' : 'false');
                tab.tabIndex = active ? 0 : -1;
            });
            panels.forEach(function (panel, i) {
                panel.classList.toggle('is-active', i === current);
            });

            if (prev) prev.disabled = current === 0;
            if (next) next.disabled = current === tabs.length - 1;
            if (count) count.textContent = (current + 1) + ' / ' + tabs.length;

            if (focus) {
                tabs[current].focus();
                if (tabs[current].scrollIntoView) {
                    tabs[current].scrollIntoView({
                        block: 'nearest',
                        inline: 'center',
                        behavior: reduce ? 'auto' : 'smooth'
                    });
                }
            }
        }

        tabs.forEach(function (tab, i) {
            tab.addEventListener('click', function () { show(i, false); });
        });

        if (prev) prev.addEventListener('click', function () { show(current - 1, true); });
        if (next) next.addEventListener('click', function () { show(current + 1, true); });

        root.addEventListener('keydown', function (event) {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight' &&
                event.key !== 'Home' && event.key !== 'End') return;

            var target = event.target;
            if (!target || target.getAttribute('data-week-tab') === null) return;
            event.preventDefault();

            if (event.key === 'ArrowLeft') show(current - 1, true);
            if (event.key === 'ArrowRight') show(current + 1, true);
            if (event.key === 'Home') show(0, true);
            if (event.key === 'End') show(tabs.length - 1, true);
        });

        show(0, false);
    }

    function boot() {
        Array.prototype.forEach.call(document.querySelectorAll('[data-weeks]'), init);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }
})();
