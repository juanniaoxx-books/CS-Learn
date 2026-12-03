/**
 * ========================================
 * 侧栏开关 Sidebar Toggle
 * 桌面端：默认展开左右栏，点击顶栏按钮收起 / 展开（选择会记住）
 * ========================================
 */

(function () {
    'use strict';

    if (window.__sidebarToggleBooted) return;
    window.__sidebarToggleBooted = true;

    var root = document.documentElement;

    var STATE = {
        nav: { className: 'nav-collapsed', storageKey: 'wb-sidebar-nav' },
        toc: { className: 'toc-collapsed', storageKey: 'wb-sidebar-toc' }
    };

    function readSaved(key, fallback) {
        try {
            return window.localStorage.getItem(key) || fallback;
        } catch (e) {
            return fallback;
        }
    }

    function save(key, value) {
        try {
            window.localStorage.setItem(key, value);
        } catch (e) {
            /* 忽略：隐私模式下无法持久化，本次会话仍然生效 */
        }
    }

    function isCollapsed(name) {
        return root.classList.contains(STATE[name].className);
    }

    function syncButtons() {
        var buttons = document.querySelectorAll('[data-sidebar-toggle]');
        Array.prototype.forEach.call(buttons, function (button) {
            var name = button.getAttribute('data-sidebar-toggle');
            if (!STATE[name]) return;

            var open = !isCollapsed(name);
            button.setAttribute('aria-expanded', open ? 'true' : 'false');
            button.setAttribute('aria-pressed', open ? 'true' : 'false');
        });
    }

    function toggle(name) {
        var state = STATE[name];
        if (!state) return;

        var collapsed = root.classList.toggle(state.className);

        // 新状态：折叠 → 记录 closed；展开 → 记录 open
        save(state.storageKey, collapsed ? 'closed' : 'open');
        syncButtons();
    }

    /**
     * 首屏状态核对：
     * HTML 头部的内联脚本已经按 localStorage 打过类；
     * 这里只处理「没有内联脚本」的兜底情况（例如旧页面缓存），
     * 并把 aria 状态同步给按钮。
     *
     * 默认展开：只有存过 'closed' 才折叠。旧版本存的是 'open'/'closed'，
     * 语义不变，因此老用户的偏好会继续生效。
     */
    function syncInitialState() {
        if (readSaved(STATE.nav.storageKey, 'open') === 'closed') {
            root.classList.add(STATE.nav.className);
        }
        if (readSaved(STATE.toc.storageKey, 'open') === 'closed') {
            root.classList.add(STATE.toc.className);
        }
        syncButtons();
    }

    function init() {
        syncInitialState();

        var buttons = document.querySelectorAll('[data-sidebar-toggle]');
        Array.prototype.forEach.call(buttons, function (button) {
            button.addEventListener('click', function () {
                toggle(button.getAttribute('data-sidebar-toggle'));
            });
        });

        // 从窄屏拉宽到桌面时，按钮的 aria 状态保持正确
        if (window.matchMedia) {
            var mql = window.matchMedia('(min-width: 76.25em)');
            var onChange = function () { syncButtons(); };
            if (mql.addEventListener) {
                mql.addEventListener('change', onChange);
            } else if (mql.addListener) {
                mql.addListener(onChange);
            }
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.WearySidebarToggle = {
        toggle: toggle,
        sync: syncButtons,
        isCollapsed: isCollapsed
    };
})();
