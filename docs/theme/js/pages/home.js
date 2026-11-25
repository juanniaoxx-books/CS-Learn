/**
 * ========================================
 * 首页逻辑：知识库卡片 · 筛选 · 排序 · 搜索
 * ========================================
 */

(function () {
    'use strict';

    if (window.__homeBooted) return;
    window.__homeBooted = true;

    var topics = [];
    var currentCate = 'all';
    var currentSort = 'default';
    var currentSearch = '';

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
                '<span class="topic-stars" aria-label="' + (t.stars || 0) + ' 星">' + starsHTML(t.stars) + '</span>' +
            '</div>';

        var attrs = ' data-cate="' + esc(t.cate) + '" data-title="' + esc(t.title) + '"';

        return ready
            ? '<article class="topic-card"' + attrs + '>' +
                  '<a class="topic-card__link" href="' + esc(base() + t.link) + '">' + inner + '</a>' +
              '</article>'
            : '<article class="topic-card is-planned"' + attrs + '>' +
                  '<div class="topic-card__link">' + inner + '</div>' +
              '</article>';
    }

    function render(list) {
        var container = document.getElementById('topicContainer');
        if (!container) return;

        if (!list.length) {
            container.innerHTML =
                '<div class="topic-empty">没有找到匹配的条目，换个关键词试试。</div>';
            return;
        }

        container.innerHTML = list.map(cardHTML).join('');
    }

    /* ---------- 统计 ---------- */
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

        if (readyEl) {
            readyEl.textContent = topics.filter(function (t) { return t.ready === true; }).length;
        }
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
            case 'stars-desc':
                out.sort(function (a, b) { return (b.stars || 0) - (a.stars || 0); });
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

    function apply() {
        var list = topics;

        if (currentCate !== 'all') {
            list = list.filter(function (t) { return t.cate === currentCate; });
        }

        if (currentSearch) {
            list = list.filter(function (t) {
                var hay = [t.title, t.desc, t.intro, t.cate].join(' ').toLowerCase();
                return hay.indexOf(currentSearch) !== -1;
            });
        }

        render(sortList(list));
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
    function loadData() {
        var url = base() + '/theme/js/data/topics.json';
        return fetch(url, { cache: 'no-cache' })
            .then(function (r) {
                if (!r.ok) throw new Error('HTTP ' + r.status);
                return r.json();
            })
            .catch(function (err) {
                console.warn('[home] 知识库数据加载失败：', err);
                return [];
            });
    }

    function init() {
        bindChips();
        bindSorts();
        bindSearch();
        bindBackToTop();

        loadData().then(function (data) {
            topics = Array.isArray(data) ? data : [];
            updateStats();
            apply();
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
