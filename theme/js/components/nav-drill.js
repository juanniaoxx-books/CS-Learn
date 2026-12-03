/**
 * ========================================
 * 侧栏分层导航 Nav Drill
 * ========================================
 *
 * 桌面端不再把整棵目录树缩进着铺开，而是一次只显示一层：
 *   - 当前笔记所在的文件夹内容（同级笔记列表）
 *   - 顶部面包屑回到任意上一层
 *   - 带子目录的行右侧有箭头，点进去再看下一层
 *
 * 移动端保持 Material 原生抽屉（它本来就是逐层进入的）。
 * 原始 nav 树仍留在 DOM 里（SEO / 无 JS 兜底），只在桌面端隐藏。
 */

(function () {
    'use strict';

    if (window.__navDrillBooted) return;
    window.__navDrillBooted = true;

    function labelOf(el) {
        if (!el) return '';
        var ellipsis = el.querySelector('.md-ellipsis');
        return (ellipsis || el).textContent.replace(/\s+/g, ' ').trim();
    }

    function parseList(ul, parent) {
        var nodes = [];

        Array.prototype.forEach.call(ul.children, function (li) {
            if (!li.classList || !li.classList.contains('md-nav__item')) return;

            var container = li.querySelector(':scope > .md-nav__container');
            var anchor = (container || li).querySelector(':scope > a.md-nav__link');

            var titleEl = anchor
                || (container && container.querySelector(':scope > .md-nav__link'))
                || li.querySelector(':scope > .md-nav__link');

            // Material 会把当前页的目录（md-nav--secondary）也塞进当前 li，
            // 那不是子章节，必须排除
            var subnav = li.querySelector(':scope > nav.md-nav:not(.md-nav--secondary)');
            var sublist = subnav ? subnav.querySelector(':scope > ul.md-nav__list') : null;

            var node = {
                li: li,
                parent: parent,
                text: labelOf(titleEl),
                href: anchor ? anchor.getAttribute('href') : null,
                active: li.classList.contains('md-nav__item--active'),
                children: []
            };

            // 先建好 node 再递归，子节点才能拿到正确的 parent
            if (sublist) node.children = parseList(sublist, node);

            nodes.push(node);
        });

        return nodes;
    }

    function indexTree(nodes, map) {
        nodes.forEach(function (node) {
            map.set(node.li, node);
            indexTree(node.children, map);
        });
    }

    function deepestActiveLi(rootList) {
        var active = rootList.querySelectorAll('li.md-nav__item--active');
        var deepest = null;

        Array.prototype.forEach.call(active, function (li) {
            // 还有 active 后代说明它不是最深层
            if (!li.querySelector(':scope > nav.md-nav li.md-nav__item--active')) {
                deepest = li;
            }
        });

        return deepest;
    }

    function init() {
        var primary = document.querySelector('.md-nav--primary');
        var rootList = primary && primary.querySelector(':scope > .md-nav__list');
        if (!rootList) return;

        var roots = parseList(rootList, null);
        var map = new Map();
        indexTree(roots, map);

        var leafLi = deepestActiveLi(rootList);
        var chain = [];

        if (leafLi) {
            var cursor = leafLi;
            while (cursor && cursor !== rootList) {
                var node = map.get(cursor);
                if (!node) break;
                chain.unshift(node);
                cursor = cursor.parentElement ? cursor.parentElement.closest('li.md-nav__item') : null;
            }
        }

        var current = chain.length ? chain[chain.length - 1] : null;
        var folder = null;
        if (current) {
            // 当前页如果有子页面（章节首页），直接看它的下一层；
            // 否则看它所在的文件夹（同级列表）。
            folder = current.children.length ? current : (chain[chain.length - 2] || null);
        }

        var panel = document.createElement('div');
        panel.className = 'nav-drill';
        primary.appendChild(panel);

        function scrollTop() {
            var wrap = primary.closest('.md-sidebar__scrollwrap');
            if (wrap) wrap.scrollTop = 0;
        }

        function open(node) {
            folder = node;
            render();
            scrollTop();
        }

        function crumbPath(node) {
            var path = [];
            var cursor = node;
            while (cursor) {
                path.unshift(cursor);
                cursor = cursor.parent;
            }
            return path;
        }

        function makeRow(node) {
            var row = document.createElement('div');
            row.className = 'nav-drill__row' + (node.active ? ' is-active' : '');

            if (node.href) {
                var link = document.createElement('a');
                link.className = 'nav-drill__link';
                link.href = node.href;
                link.textContent = node.text;
                if (node.active) link.setAttribute('aria-current', 'page');
                row.appendChild(link);
            } else {
                var button = document.createElement('button');
                button.type = 'button';
                button.className = 'nav-drill__link' + (node.children.length ? ' is-group' : '');
                button.textContent = node.text;
                if (node.children.length) {
                    button.addEventListener('click', function () { open(node); });
                }
                row.appendChild(button);
            }

            // 有 href 又有子目录：文字去章节首页，右侧箭头逐层进入
            if (node.href && node.children.length) {
                var more = document.createElement('button');
                more.type = 'button';
                more.className = 'nav-drill__more';
                more.title = '展开「' + node.text + '」';
                more.setAttribute('aria-label', '展开「' + node.text + '」');
                more.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
                more.addEventListener('click', function () { open(node); });
                row.appendChild(more);
            }

            return row;
        }

        function render() {
            panel.textContent = '';

            if (folder) {
                var all = document.createElement('button');
                all.type = 'button';
                all.className = 'nav-drill__all';
                all.innerHTML = '<span class="nav-drill__all-icon">≡</span><span>全部章节</span>';
                all.addEventListener('click', function () { open(null); });
                panel.appendChild(all);

                var crumbs = document.createElement('nav');
                crumbs.className = 'nav-drill__crumbs';
                crumbs.setAttribute('aria-label', '当前位置');

                var path = crumbPath(folder);
                path.forEach(function (node, i) {
                    if (i > 0) {
                        var sep = document.createElement('span');
                        sep.className = 'nav-drill__sep';
                        sep.textContent = '›';
                        crumbs.appendChild(sep);
                    }

                    var isLast = i === path.length - 1;
                    if (isLast) {
                        var here = document.createElement('span');
                        here.className = 'nav-drill__crumb is-current';
                        here.textContent = node.text;
                        here.setAttribute('aria-current', 'true');
                        crumbs.appendChild(here);
                    } else {
                        var up = document.createElement('button');
                        up.type = 'button';
                        up.className = 'nav-drill__crumb';
                        up.textContent = node.text;
                        up.addEventListener('click', function () { open(node); });
                        crumbs.appendChild(up);
                    }
                });

                panel.appendChild(crumbs);
            } else {
                var rootLabel = document.createElement('div');
                rootLabel.className = 'nav-drill__root';
                rootLabel.textContent = '全部章节';
                panel.appendChild(rootLabel);
            }

            var list = document.createElement('div');
            list.className = 'nav-drill__list';

            var items = folder ? folder.children : roots;
            items.forEach(function (node) {
                list.appendChild(makeRow(node));
            });

            panel.appendChild(list);
        }

        render();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
