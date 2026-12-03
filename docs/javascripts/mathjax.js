/**
 * ========================================
 * MathJax 按需加载
 * ========================================
 *
 * tex-mml-svg.js 有 2MB，但全站只有少数页面写公式。
 * 以前每个页面都会同步下载并启动 MathJax，首屏白白等一大截；
 * 这里先看页面里有没有 arithmatex 片段，有才去加载。
 */

(function () {
    'use strict';

    if (window.__mathjaxBooted) return;
    window.__mathjaxBooted = true;

    function basePath() {
        var script = document.currentScript;
        if (script && script.src) {
            // .../javascripts/mathjax.js -> .../javascripts/
            return script.src.replace(/mathjax\.js(\?.*)?$/, '');
        }
        return '/javascripts/';
    }

    function hasMath() {
        return !!(document.querySelector('.arithmatex') || document.querySelector('mjx-container'));
    }

    var queueTimer = null;
    var running = false;

    function typeset() {
        if (running || !window.MathJax || typeof MathJax.typesetPromise !== 'function') return;
        running = true;
        if (typeof MathJax.typesetClear === 'function') MathJax.typesetClear();
        if (typeof MathJax.texReset === 'function') MathJax.texReset();
        return MathJax.typesetPromise().catch(function (err) {
            console.warn('[mathjax] typeset failed', err);
        }).then(function () {
            running = false;
        });
    }

    function schedule() {
        window.clearTimeout(queueTimer);
        queueTimer = window.setTimeout(typeset, 30);
    }

    function loadMathJax() {
        window.MathJax = {
            tex: {
                inlineMath: [['\\(', '\\)'], ['$', '$']],
                displayMath: [['\\[', '\\]'], ['$$', '$$']],
                processEscapes: true,
                processEnvironments: true
            },
            svg: { fontCache: 'global' },
            options: {
                ignoreHtmlClass: '.*|',
                processHtmlClass: 'arithmatex'
            }
        };

        var el = document.createElement('script');
        el.src = basePath() + 'mathjax/tex-mml-svg.js';
        el.async = true;
        el.addEventListener('load', function () {
            if (window.MathJax && MathJax.startup && MathJax.startup.promise) {
                MathJax.startup.promise.then(schedule).catch(function (err) {
                    console.warn('[mathjax] startup failed', err);
                });
            } else {
                schedule();
            }
            if (typeof document$ !== 'undefined') {
                document$.subscribe(schedule);
            }
        });
        document.head.appendChild(el);
    }

    function init() {
        if (hasMath()) loadMathJax();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
