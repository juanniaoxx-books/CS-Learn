/**
 * ========================================
 * 首页逻辑：知识库卡片 · 视图 · 筛选 · 排序 · 搜索
 * ========================================
 *
 * 默认只展示「已整理」的成稿笔记，避免一进站就是几百张
 * 「规划中」的灰色卡片；想看书单时再切到「全部书目」。
 */

(function () {
    'use strict';

    if (window.__homeBooted) return;
    window.__homeBooted = true;

    var PAGE_SIZE = 24;

    var topics = [];
    var currentView = 'ready';      // ready | all
    var currentCate = 'all';
    var currentSort = 'updated-desc';
    var currentSearch = '';
    var shown = PAGE_SIZE;

    var LEVEL = {
        beginner: { label: '入门', cls: 'beginner' },
        intermediate: { label: '中级', cls: 'intermediate' },
        advanced: { label: '进阶', cls: 'advanced' }
    };

    var DIFF_ORDER = { beginner: 0, intermediate: 1, advanced: 2 };

    /* ---------- 工具 ---------- */
    function esc(str) {
        return String(str == null ? '' : str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function base() {
        return window.baseUrl || '';
    }

    function starsHTML(n) {
        var full = Math.max(0, Math.min(5, n || 0));
        var html = '';
        for (var i = 0; i < 5; i++) {
            html += i < full ? '★' : '<span class="dim">★</span>';
        }
        return html;
    }

    /* ---------- 卡片 ---------- */
    function cardHTML(t) {
        var ready = t.ready === true;
        var level = LEVEL[t.difficulty] || { label: t.difficulty || '', cls: '' };

        var thumb = t.img
            ? '<span class="topic-thumb"><img src="' + esc(base() + t.img) + '" alt="" loading="lazy" decoding="async"></span>'
            : '<span class="topic-thumb" style="background:' + esc(t.iconBg || 'var(--bg-muted)') + '">' + esc(t.icon || '📖') + '</span>';

        var badge = ready
            ? '<span class="topic-badge is-ready">已整理</span>'
            : '<span class="topic-badge is-planned">规划中</span>';

        // 还没读的书打星没有意义，只在成稿卡片上显示评分
        var stars = ready && t.stars
            ? '<span class="topic-stars" aria-label="' + (t.stars || 0) + ' 星">' + starsHTML(t.stars) + '</span>'
            : '';

        var inner =
            '<div class="topic-card__head">' +
                thumb +
                '<div class="topic-card__headtext">' +
                    '<h3 class="topic-title">' + esc(t.title) + '</h3>' +
                    '<p class="topic-desc">' + esc(t.desc) + '</p>' +
                '</div>' +
                badge +
            '</div>' +
            '<p class="topic-intro">' + esc(t.intro) + '</p>' +
            '<div class="topic-meta">' +
                '<span class="topic-level ' + level.cls + '">' + esc(level.label) + '</span>' +
                stars +
            '</div>';

        var attrs = ' data-cate="' + esc(t.cate) + '" data-title="' + esc(t.title) + '"';

        if (!ready) {
            return '<article class="topic-card is-planned"' + attrs + '>' +
                  '<div class="topic-card__link">' + inner + '</div>' +
              '</article>';
        }

        var updated = t.updated
            ? '<span class="topic-updated" title="' + esc(t.latestTitle || '') + '">更新于 ' + esc(t.updated) + '</span>'
            : '<span class="topic-updated"></span>';
        var latestHref = t.latestUrl ? base() + t.latestUrl : base() + t.link;
        var latestButton = t.latestTitle && t.latestTitle !== t.title
            ? '<a class="topic-latest" href="' + esc(latestHref) + '" title="' +
                esc(t.latestTitle) + '">' +
                '<svg class="topic-latest__icon" viewBox="0 0 16 16" aria-hidden="true" focusable="false">' +
                    '<circle cx="8" cy="8" r="5.6" fill="none" stroke="currentColor" stroke-width="1.3"></circle>' +
                    '<path d="M8 4.9V8l2.2 1.3" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"></path>' +
                '</svg>' +
                '<span class="topic-latest__text">最近：' + esc(t.latestTitle) + '</span>' +
              '</a>'
            : '';
        var footer = '<div class="topic-card__footer">' + updated + '</div>';

        return '<article class="topic-card"' + attrs + '>' +
                  '<a class="topic-card__link" href="' + esc(base() + t.link) + '">' + inner + '</a>' +
                  latestButton +
                  footer +
              '</article>';
    }

    function emptyHTML() {
        if (currentView === 'ready' && !currentSearch && currentCate === 'all') {
            return '<div class="topic-empty">还没有可展示的笔记。把页面加进 nav，卡片会自动生成。</div>';
        }
        if (currentView === 'ready') {
            return '<div class="topic-empty">这个范围内还没有成稿的笔记。' +
                '<button type="button" class="link-btn" data-switch-view="all">看看全部书目</button></div>';
        }
        return '<div class="topic-empty">没有找到匹配的条目，换个关键词试试。</div>';
    }

    function render(list, total) {
        var container = document.getElementById('topicContainer');
        if (!container) return;

        if (!total) {
            container.innerHTML = emptyHTML();
        } else {
            container.innerHTML = list.map(cardHTML).join('');
        }

        // 空状态里的「看看全部书目」按钮
        var switcher = container.querySelector('[data-switch-view]');
        if (switcher) {
            switcher.addEventListener('click', function () {
                setView(switcher.getAttribute('data-switch-view'));
            });
        }

        updateLoadMore(total);
    }

    function updateLoadMore(total) {
        var btn = document.getElementById('loadMore');
        if (!btn) return;

        var remaining = total - shown;
        if (remaining > 0) {
            btn.hidden = false;
            btn.textContent = '显示更多（还有 ' + remaining + ' 本）';
        } else {
            btn.hidden = true;
        }
    }

    /* ---------- 统计 / 文案 ---------- */
    function readyCount() {
        return topics.filter(function (t) { return t.ready === true; }).length;
    }

    function updateStats() {
        var totalEl = document.getElementById('topicCount');
        var cateEl = document.getElementById('categoryCount');
        var readyEl = document.getElementById('readyCount');

        if (totalEl) totalEl.textContent = topics.length;

        if (cateEl) {
            var set = {};
            topics.forEach(function (t) { set[t.cate] = 1; });
            cateEl.textContent = Object.keys(set).length;
        }

        if (readyEl) readyEl.textContent = readyCount();

        var readyTab = document.getElementById('readyTabCount');
        var allTab = document.getElementById('allTabCount');
        if (readyTab) readyTab.textContent = readyCount();
        if (allTab) allTab.textContent = topics.length;
    }

    function categoryLabel() {
        var chip = document.querySelector('.chip[data-category].active');
        return chip ? chip.textContent.trim() : '全部';
    }

    function updateSummary(total, readyNum) {
        var el = document.getElementById('librarySummary');
        if (!el) return;

        if (currentSearch) {
            el.textContent = '找到 ' + total + ' 条匹配的' +
                (currentView === 'ready' ? '笔记' : '书目') + '。';
            return;
        }

        var prefix = currentCate !== 'all' ? categoryLabel() + ' · ' : '';
        var orderText = currentSort === 'updated-desc' ? '按最近更新时间排序。' : '按当前排序。';
        el.textContent = prefix + (currentView === 'ready'
            ? '共 ' + total + ' 篇成稿笔记，' + orderText
            : '共 ' + total + ' 本，其中 ' + readyNum + ' 本已成稿；虚线为计划中的书。');
    }

    /* ---------- 排序 ---------- */
    function sortList(list) {
        var out = list.slice();

        switch (currentSort) {
            case 'difficulty-asc':
                out.sort(function (a, b) {
                    return (DIFF_ORDER[a.difficulty] ?? 9) - (DIFF_ORDER[b.difficulty] ?? 9);
                });
                break;
            case 'difficulty-desc':
                out.sort(function (a, b) {
                    return (DIFF_ORDER[b.difficulty] ?? -1) - (DIFF_ORDER[a.difficulty] ?? -1);
                });
                break;
            case 'updated-desc':
                out.sort(function (a, b) {
                    var diff = (b.updatedTs || 0) - (a.updatedTs || 0);
                    if (diff) return diff;
                    return (b.ready === true ? 1 : 0) - (a.ready === true ? 1 : 0);
                });
                break;
            case 'stars-desc':
                out.sort(function (a, b) {
                    return (b.stars || 0) - (a.stars || 0);
                });
                break;
            case 'name-asc':
                out.sort(function (a, b) { return a.title.localeCompare(b.title, 'zh-Hans-CN'); });
                break;
            default:
                // 默认：已整理的排在前面，其余保持数据原顺序
                out.sort(function (a, b) {
                    return (b.ready === true ? 1 : 0) - (a.ready === true ? 1 : 0);
                });
        }

        return out;
    }

    /* 按当前视图 / 分类 / 关键词过滤，返回排好序的列表 */
    function filtered() {
        var list = topics;

        if (currentView === 'ready') {
            list = list.filter(function (t) { return t.ready === true; });
        }

        if (currentCate !== 'all') {
            list = list.filter(function (t) { return t.cate === currentCate; });
        }

        if (currentSearch) {
            list = list.filter(function (t) {
                var hay = [t.title, t.desc, t.intro, t.cate].join(' ').toLowerCase();
                return hay.indexOf(currentSearch) !== -1;
            });
        }

        return sortList(list);
    }

    /* 条件变化：回到第一页 */
    function apply() {
        var sorted = filtered();
        shown = PAGE_SIZE;

        var readyNum = sorted.filter(function (t) { return t.ready === true; }).length;

        render(sorted.slice(0, shown), sorted.length);
        updateSummary(sorted.length, readyNum);

    }

    /* 点「显示更多」：保留当前分页，多渲染一页 */
    function loadMore() {
        var sorted = filtered();
        shown += PAGE_SIZE;
        render(sorted.slice(0, shown), sorted.length);
    }

    /* ---------- 视图切换 ---------- */
    function setView(view) {
        if (view !== 'ready' && view !== 'all') return;
        currentView = view;

        document.querySelectorAll('.view-tab').forEach(function (btn) {
            var active = btn.getAttribute('data-view') === view;
            btn.classList.toggle('is-active', active);
            btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        });

        apply();
    }

    function bindViewTabs() {
        document.querySelectorAll('.view-tab').forEach(function (btn) {
            btn.addEventListener('click', function () {
                setView(btn.getAttribute('data-view'));
            });
        });

        var more = document.getElementById('loadMore');
        if (more) {
            more.addEventListener('click', loadMore);
        }
    }

    /* ---------- 交互绑定 ---------- */
    function bindChips() {
        document.querySelectorAll('.chip[data-category]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                document.querySelectorAll('.chip[data-category]').forEach(function (b) {
                    b.classList.remove('active');
                });
                btn.classList.add('active');
                currentCate = btn.dataset.category;
                apply();
            });
        });
    }

    function bindSorts() {
        document.querySelectorAll('.sort-btn').forEach(function (btn) {
            btn.addEventListener('click', function () {
                document.querySelectorAll('.sort-btn').forEach(function (b) {
                    b.classList.remove('active');
                });
                btn.classList.add('active');
                currentSort = btn.dataset.sort;
                apply();
            });
        });
    }

    function bindSearch() {
        var input = document.getElementById('homeSearchInput');
        if (!input) return;
        input.addEventListener('input', function () {
            currentSearch = input.value.toLowerCase().trim();
            apply();
        });
    }

    function bindBackToTop() {
        var btn = document.getElementById('backToTop');
        if (!btn) return;

        window.addEventListener('scroll', function () {
            btn.style.display = window.scrollY > 500 ? 'flex' : 'none';
        }, { passive: true });

        btn.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    /* ---------- 数据加载 ---------- */
    function fetchJSON(url, fallback) {
        return fetch(url, { cache: 'no-cache' })
            .then(function (r) {
                if (!r.ok) throw new Error('HTTP ' + r.status);
                return r.json();
            })
            .catch(function (err) {
                console.warn('[home] 数据加载失败：', url, err);
                return fallback;
            });
    }

    function loadData() {
        return Promise.all([
            fetchJSON(base() + '/theme/js/data/topics.json', []),
            fetchJSON(base() + '/theme/js/data/updates.json', { items: {} })
        ]);
    }

    function hideEmptyChips() {
        var used = {};
        topics.forEach(function (t) { used[t.cate] = 1; });
        document.querySelectorAll('.chip[data-category]').forEach(function (btn) {
            var cate = btn.getAttribute('data-category');
            btn.hidden = cate !== 'all' && !used[cate];
        });
    }

    function init() {
        bindViewTabs();
        bindChips();
        bindSorts();
        bindSearch();
        bindBackToTop();

        loadData().then(function (result) {
            var listData = result[0];
            var updateData = result[1] || {};
            var items = updateData.items || {};

            topics = Array.isArray(listData) ? listData : [];
            topics.forEach(function (topic) {
                var update = items[topic.link];
                if (!update) return;
                topic.updated = update.updated;
                topic.updatedTs = update.ts;
                topic.latestUrl = update.latestUrl;
                topic.latestTitle = update.latestTitle;
            });

            hideEmptyChips();
            updateStats();
            setView('ready');
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
