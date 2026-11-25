/**
 * ========================================
 * 浏览位置记忆 Scroll Memory
 * 刷新 / 前进后退时回到上次停留的位置（不是顶部）。
 * 位置按页面路径存在 sessionStorage，每个标签页独立。
 * ========================================
 */

(function () {
    'use strict';

    if (window.__scrollMemoryInit) return;
    window.__scrollMemoryInit = true;

    var KEY_PREFIX = 'scroll:';
    var MAX_AGE = 12 * 60 * 60 * 1000;   // 超过 12 小时就不再还原
    var MIN_RESTORE = 60;                // 顶部 60px 内不值得还原
    var ATTEMPTS = [0, 80, 200, 400, 700, 1100];

    var store = openStore();
    var memory = {};

    /* ---------- 存储 ---------- */
    function openStore() {
        try {
            var s = window.sessionStorage;
            s.setItem('__scroll_probe__', '1');
            s.removeItem('__scroll_probe__');
            return s;
        } catch (err) {
            return null;
        }
    }

    function pageKey() {
        // 忽略 hash：同一页面只有一个位置
        return KEY_PREFIX + location.pathname + location.search;
    }

    function read() {
        var raw = null;
        try {
            raw = store ? store.getItem(pageKey()) : memory[pageKey()];
        } catch (err) {
            raw = memory[pageKey()];
        }
        if (!raw) return null;
        try {
            var data = JSON.parse(raw);
            if (!data || typeof data.y !== 'number') return null;
            if (data.t && Date.now() - data.t > MAX_AGE) return null;
            return data;
        } catch (err) {
            return null;
        }
    }

    function write(data) {
        var raw = JSON.stringify(data);
        try {
            if (store) {
                store.setItem(pageKey(), raw);
                return;
            }
        } catch (err) {
            /* 写不进去就走内存 */
        }
        memory[pageKey()] = raw;
    }

    /* ---------- 保存 ---------- */
    var saveTimer = null;

    function position() {
        return window.pageYOffset || document.documentElement.scrollTop || 0;
    }

    function save() {
        write({ y: Math.round(position()), t: Date.now() });
    }

    function scheduleSave() {
        if (saveTimer) return;
        saveTimer = window.setTimeout(function () {
            saveTimer = null;
            save();
        }, 200);
    }

    /* ---------- 还原 ---------- */
    function navType() {
        try {
            var entries = performance.getEntriesByType && performance.getEntriesByType('navigation');
            if (entries && entries.length && entries[0].type) return entries[0].type;
        } catch (err) { /* ignore */ }
        try {
            var legacy = performance.navigation;
            if (legacy) {
                if (legacy.type === 1) return 'reload';
                if (legacy.type === 2) return 'back_forward';
                if (legacy.type === 0) return 'navigate';
            }
        } catch (err) { /* ignore */ }
        return '';
    }

    // 主题里 html { scroll-behavior: smooth }，这里强制瞬时跳，避免"从顶部滑下来"
    function jumpTo(y) {
        var root = document.documentElement;
        var prev = root.style.scrollBehavior;
        root.style.scrollBehavior = 'auto';
        window.scrollTo(0, y);
        root.style.scrollBehavior = prev;
    }

    function maxScroll() {
        return Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    }

    function restore() {
        var data = read();
        if (!data || data.y < MIN_RESTORE) return;

        var type = navType();
        var hash = location.hash;

        // 点目录/外链带着锚点进来：让锚点生效
        if (hash && hash.length > 1 && type !== 'reload' && type !== 'back_forward') return;

        // 只有刷新和前进后退才还原；普通跳转（点导航）仍回到顶部
        if (type && type !== 'reload' && type !== 'back_forward') return;

        var target = data.y;
        var aborted = false;

        function abort() {
            aborted = true;
            scheduleSave();
        }

        ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (name) {
            window.addEventListener(name, abort, { once: true, passive: true });
        });

        ATTEMPTS.forEach(function (delay) {
            window.setTimeout(function () {
                if (aborted) return;
                jumpTo(Math.min(target, maxScroll()));
            }, delay);
        });
    }

    /* ---------- 启动 ---------- */
    if ('scrollRestoration' in history) {
        history.scrollRestoration = 'manual';   // 交给本模块，避免和浏览器打架
    }

    window.addEventListener('scroll', scheduleSave, { passive: true });
    window.addEventListener('pagehide', save);
    document.addEventListener('visibilitychange', function () {
        if (document.visibilityState === 'hidden') save();
    });

    restore();
})();
