/**
 * ========================================
 * 主题入口：按需加载页面模块
 * 只负责加载，不含任何视觉逻辑
 * ========================================
 */

(function () {
    'use strict';

    if (window.__themeBooted) return;
    window.__themeBooted = true;

    /* ---------- 1. 定位 theme/js/ 目录 ---------- */
    function resolveScriptInfo() {
        var script = document.currentScript;
        if (!script) {
            var scripts = document.getElementsByTagName('script');
            for (var i = scripts.length - 1; i >= 0; i--) {
                if (/\/theme\/js\/main\.js(\?|$)/.test(scripts[i].src)) {
                    script = scripts[i];
                    break;
                }
            }
        }
        if (!script || !script.src) return { base: '/theme/js/', query: '' };
        var src = script.src;
        var q = src.indexOf('?');
        return {
            // script.src 已被浏览器解析为绝对地址，直接截断即可
            base: src.replace(/theme\/js\/main\.js(\?.*)?$/, 'theme/js/'),
            // 把 main.js 自己的版本号传给按需加载的模块，改组件后加在 mkdocs.yml 的 ?v= 上即可刷新缓存
            query: q >= 0 ? src.slice(q) : ''
        };
    }

    var scriptInfo = resolveScriptInfo();
    var basePath = scriptInfo.base;
    var cacheQuery = scriptInfo.query;

    /* ---------- 2. 页面判定 ---------- */
    function hasHomeContainer() {
        return !!document.getElementById('topicContainer');
    }

    function hasDocContent() {
        // 注意：Material 里 .md-content__inner 与 .md-typeset 是同一个元素
        return !!document.querySelector('.md-content .md-typeset, .md-content__inner');
    }

    /* ---------- 3. 模块清单 ---------- */
    var commonModules = [
        'components/nav-drill.js',
        'components/sidebar-toggle.js',
        'components/toc-mobile.js',
        'components/toc-collapse.js',
        'components/scroll-progress.js',
        'components/scroll-memory.js',
        'components/gallery.js',
        'components/page-nav.js',
        'components/weeks.js'
    ];

    function pageModules() {
        var list = [];
        if (hasHomeContainer()) {
            list.push('pages/home.js');
        }
        if (hasDocContent()) {
            list.push('components/collapsible.js');
            list.push('components/checklist.js');
            list.push('components/video-bookmark.js');
            list.push('components/algo-player.js');
            list.push('components/scene-player.js');
            list.push('pages/docs.js');
        }
        return list;
    }

    /* ---------- 4. 顺序加载 ---------- */
    function loadScript(relativePath) {
        return new Promise(function (resolve) {
            var src = basePath + relativePath + cacheQuery;
            if (document.querySelector('script[src="' + src + '"]')) return resolve();

            var el = document.createElement('script');
            el.src = src;
            el.onload = resolve;
            el.onerror = function () {
                console.warn('[theme] 模块加载失败：', src);
                resolve();
            };
            document.body.appendChild(el);
        });
    }

    function loadAll(list) {
        // 各模块互不依赖，并行加载，避免串行请求把首屏拖成一串瀑布
        return Promise.all(list.map(loadScript));
    }

    function boot() {
        loadAll(commonModules).then(function () {
            return loadAll(pageModules());
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }
})();
