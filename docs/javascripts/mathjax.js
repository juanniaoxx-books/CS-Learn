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

    function typeset() {
        if (!window.MathJax || typeof MathJax.typesetPromise !== 'function') return;
        if (typeof MathJax.typesetClear === 'function') MathJax.typesetClear();
        if (typeof MathJax.texReset === 'function') MathJax.texReset();
        return MathJax.typesetPromise().catch(function (err) {
            console.warn('[mathjax] typeset failed', err);
        });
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
            typeset();
            if (typeof document$ !== 'undefined') {
                document$.subscribe(typeset);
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
