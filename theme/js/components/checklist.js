/**
 * ========================================
 * 可勾选清单 Checklist
 * 点击折叠列表的 ❌ 徽标、或任务列表的复选框，
 * 即标记完成；状态写入 localStorage，刷新、换页后仍在。
 * ========================================
 */

(function () {
    'use strict';

    if (window.__checklistInit) return;
    window.__checklistInit = true;

    var STORAGE_KEY = 'site.checklist.v1';
    var state = loadState();

    /* ---------- 存取 ---------- */
    function loadState() {
        try {
            var raw = window.localStorage.getItem(STORAGE_KEY);
            var data = raw ? JSON.parse(raw) : null;
            return data && typeof data === 'object' ? data : {};
        } catch (err) {
            return {};
        }
    }

    function saveState() {
        try {
            window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
        } catch (err) {
            /* 隐私模式下写不进去：状态只在当前页面有效 */
        }
    }

    function normalize(text) {
        return String(text || '').replace(/\s+/g, ' ').trim();
    }

    function hasState(key) {
        return Object.prototype.hasOwnProperty.call(state, key);
    }

    function isDone(key) {
        return state[key] === 1;
    }

    function setDone(key, done) {
        // 显式存 0/1：这样"把页面里原本的 ✅ 取消掉"也能被记住
        state[key] = done ? 1 : 0;
        saveState();
    }

    /* ---------- 1. 折叠列表徽标 ---------- */
    function badgeLabel(item) {
        var label = item.querySelector('span');
        if (!label) return '';
        var clone = label.cloneNode(true);
        Array.prototype.forEach.call(
            clone.querySelectorAll('.item-icon, .item-badge, .toggle-icon'),
            function (el) {
                if (el.parentNode) el.parentNode.removeChild(el);
            }
        );
        return normalize(clone.textContent);
    }

    function paintBadge(badge, done) {
        badge.textContent = done ? '✅' : '❌';
        badge.classList.toggle('item-badge-complete', done);
        badge.classList.toggle('item-badge-incomplete', !done);
        badge.setAttribute('aria-pressed', done ? 'true' : 'false');
        badge.title = done ? '已完成（点击取消）' : '点击标记完成';
    }

    function toggleBadge(badge) {
        var key = badge.dataset.checkKey;
        if (!key) return;
        var done = !isDone(key);
        setDone(key, done);
        paintBadge(badge, done);
        refreshCounts();
    }

    function initBadges() {
        Array.prototype.forEach.call(
            document.querySelectorAll('.collapsible-item'),
            function (item) {
                var badge = item.querySelector('.item-badge');
                if (!badge) return;

                // 只接管纯 ❌ / ✅；"❌ 🔒" 这类锁定项保持只读
                var text = normalize(badge.textContent);
                if (text !== '❌' && text !== '✅') return;

                var label = badgeLabel(item);
                if (!label) return;

                var key = 'b|' + label;
                badge.dataset.checkKey = key;
                badge.classList.add('item-badge-toggle');
                badge.setAttribute('role', 'button');
                badge.setAttribute('tabindex', '0');
                badge.setAttribute('aria-label', label);

                var authored = normalize(badge.textContent) === '✅';
                paintBadge(badge, hasState(key) ? isDone(key) : authored);

                badge.addEventListener('click', function (e) {
                    // 徽标在 <a> 里，别跟着跳转
                    e.preventDefault();
                    e.stopPropagation();
                    toggleBadge(badge);
                });

                badge.addEventListener('keydown', function (e) {
                    if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') {
                        e.preventDefault();
                        e.stopPropagation();
                        toggleBadge(badge);
                    }
                });
            }
        );
    }

    /* ---------- 2. 折叠头部的进度 ---------- */
    function refreshCounts() {
        Array.prototype.forEach.call(
            document.querySelectorAll('.collapsible'),
            function (block) {
                var badges = block.querySelectorAll('.item-badge-toggle');
                if (!badges.length) return;

                // 只有整块都能勾选才改成 (已完成/总数)；
                // 混合了锁定项（❌ 🔒）的章节保持原样，避免误读
                if (block.querySelector('.item-badge:not(.item-badge-toggle)')) return;

                var count = block.querySelector('.collapsible-header .collapsible-count');
                if (!count) return;

                var done = 0;
                Array.prototype.forEach.call(badges, function (badge) {
                    if (normalize(badge.textContent) === '✅') done++;
                });

                count.textContent = '(' + done + '/' + badges.length + ')';
                count.title = '已完成 ' + done + ' / ' + badges.length;
            }
        );
    }

    /* ---------- 3. Markdown 任务列表 ---------- */
    function taskLabel(li) {
        var clone = li.cloneNode(true);
        Array.prototype.forEach.call(
            clone.querySelectorAll('.task-list-control, .task-list-indicator, input'),
            function (el) {
                if (el.parentNode) el.parentNode.removeChild(el);
            }
        );
        return normalize(clone.textContent);
    }

    function initTasks() {
        Array.prototype.forEach.call(
            document.querySelectorAll('li.task-list-item'),
            function (li) {
                var box = li.querySelector('input[type="checkbox"]');
                if (!box) return;

                var label = taskLabel(li);
                if (!label) return;

                var key = 't|' + label;
                box.disabled = false;           // 默认是只读的，这里放开
                box.dataset.checkKey = key;
                var authored = box.checked;
                box.checked = hasState(key) ? isDone(key) : authored;
                box.setAttribute('aria-label', label);

                box.addEventListener('change', function () {
                    setDone(key, box.checked);
                });

                // 文字在 label 外面，点整行也能勾
                li.addEventListener('click', function (e) {
                    if (e.target === box) return;
                    if (e.target.closest && e.target.closest('.task-list-control')) return;
                    box.checked = !box.checked;
                    setDone(key, box.checked);
                });
            }
        );
    }

    /* ---------- 启动 ---------- */
    function init() {
        initBadges();
        initTasks();
        refreshCounts();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
