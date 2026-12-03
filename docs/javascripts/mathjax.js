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
        if (!script) {
            // Material 动态加载 / 延迟执行时 currentScript 可能为空；
            // 从页面里的 mathjax.js 标签反推站点根路径。
            var scripts = document.querySelectorAll('script[src*="javascripts/mathjax.js"]');
            script = scripts.length ? scripts[scripts.length - 1] : null;
        }
        if (script && script.src) {
            // .../javascripts/mathjax.js -> .../javascripts/
            return script.src.replace(/mathjax\.js(\?.*)?$/, '');
        }

        // 最后兜底：从主题 CSS 的位置推导站点前缀（兼容 /Algorithm-notes/ 这种子路径）。
        var css = document.querySelector('link[href*="/theme/css/main.css"]');
        if (css && css.href) {
            var cut = css.href.indexOf('/theme/css/main.css');
            if (cut >= 0) return css.href.slice(0, cut + 1) + 'javascripts/';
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
