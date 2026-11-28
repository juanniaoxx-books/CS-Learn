/**
 * ========================================
 * 题解动画播放器 Algo Player
 * 数据：hooks/algo_player.py 写入的 JSON（data-algo-spec）
 * 职责：单步渲染「代码行 + 数组 + 指针 + 哈希表 + 字幕」
 * ======================================== */

(function () {
    'use strict';

    if (window.__algoPlayerBooted) return;
    window.__algoPlayerBooted = true;

    var SPEEDS = [0.75, 1, 1.25, 1.5, 2];
    var DEFAULT_MS = 1500;

    var ICONS = {
        play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8 5v14l11-7z"/></svg>',
        pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 5h3.2v14H7zm6.8 0H17v14h-3.2z"/></svg>'
    };

    function esc(value) {
        return String(value).replace(/[&<>"']/g, function (ch) {
            return {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#39;'
            }[ch];
        });
    }

    function isReducedMotion() {
        return !!(window.matchMedia &&
            window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    }

    function expandFrames(spec) {
        var base = (spec.array || []).slice();
        var state = { array: base, pointers: {}, map: [], visited: [] };

        return (spec.frames || []).map(function (frame) {
            if (frame.array && frame.array.length) state.array = frame.array;
            if (frame.pointers !== undefined) state.pointers = frame.pointers || {};
            if (frame.map !== undefined) state.map = frame.map || [];
            if (frame.visited !== undefined) state.visited = frame.visited || [];

            return {
                line: frame.line,
                caption: frame.caption || '',
                tone: frame.tone || 'info',
                duration: frame.duration || 0,
                need: frame.need,
                result: frame.result,
                mapHit: frame.mapHit,
                array: state.array,
                pointers: state.pointers,
                map: state.map,
                visited: state.visited
            };
        });
    }

    function initPlayer(root) {
        if (root.getAttribute('data-algo-ready') === '1') return;

        var specNode = root.querySelector('[data-algo-spec]');
        if (!specNode) return;

        var spec;
        try {
            spec = JSON.parse(specNode.textContent || '{}');
        } catch (err) {
            console.warn('[algo-player] 步骤数据解析失败', err);
            return;
        }

        var frames = expandFrames(spec);
        if (!frames.length) return;

        root.setAttribute('data-algo-ready', '1');

        var canvas = root.querySelector('[data-canvas]');
        var noteEl = root.querySelector('[data-note]');
        var counterEl = root.querySelector('[data-counter]');
        var fillEl = root.querySelector('[data-fill]');
        var progressEl = root.querySelector('.algo-progress');
        var playBtn = root.querySelector('[data-act="toggle"]');
        var speedBtn = root.querySelector('[data-act="speed"]');
        var codeLines = root.querySelectorAll('.algo-line');

        var baseArray = frames[0].array;
        var targetChip = spec.target != null
            ? '<span class="algo-chip algo-chip--target">target = ' + esc(spec.target) + '</span>'
            : '';

        canvas.innerHTML =
            '<div class="algo-canvas__bar">' +
                '<span class="algo-canvas__label">nums</span>' +
                targetChip +
                '<span class="algo-chip algo-chip--need" data-need hidden></span>' +
            '</div>' +
            '<div class="algo-array-wrap">' +
                '<div class="algo-pointers" data-pointers></div>' +
                '<div class="algo-array" data-array></div>' +
            '</div>' +
            '<div class="algo-canvas__bottom">' +
                '<div class="algo-map">' +
                    '<div class="algo-map__title">' + esc(spec.mapTitle || 'map') + '</div>' +
                    '<div class="algo-map__rows" data-map></div>' +
                    '<div class="algo-map__empty" data-map-empty>空表</div>' +
                '</div>' +
                '<div class="algo-result" data-result hidden>' +
                    '<span class="algo-result__label">返回</span>' +
                    '<span data-result-value></span>' +
                '</div>' +
            '</div>';

        var hasMap = !!spec.mapTitle || frames.some(function (frame) {
            return frame.map && frame.map.length > 0;
        });
        if (!hasMap) {
            var mapBox = canvas.querySelector('.algo-map');
            if (mapBox) mapBox.hidden = true;
        }

        var arrayEl = canvas.querySelector('[data-array]');
        var pointerEl = canvas.querySelector('[data-pointers]');
        var mapEl = canvas.querySelector('[data-map]');
        var mapEmptyEl = canvas.querySelector('[data-map-empty]');
        var needEl = canvas.querySelector('[data-need]');
        var resultEl = canvas.querySelector('[data-result]');
        var resultValueEl = canvas.querySelector('[data-result-value]');

        /* ---------- 渲染 ---------- */

        var lastArrayKey = null;

        function renderArray(values) {
            var key = JSON.stringify(values);
            if (key === lastArrayKey) return;
            lastArrayKey = key;

            arrayEl.innerHTML = values.map(function (value, i) {
                return '<div class="algo-cell" data-idx="' + i + '">' +
                    '<span class="algo-cell__val">' + esc(value) + '</span>' +
                    '<span class="algo-cell__idx">' + i + '</span>' +
                '</div>';
            }).join('');
        }

        function paintCells(frame) {
            var pointers = frame.pointers || {};

            var visited = frame.visited || [];
            var result = frame.result || [];

            Array.prototype.forEach.call(arrayEl.children, function (cell, i) {
                cell.removeAttribute('data-ptr-tone');
                cell.classList.toggle('is-visited', visited.indexOf(i) >= 0);
                cell.classList.toggle('is-result', result.indexOf(i) >= 0);
            });

            Object.keys(pointers).forEach(function (name, order) {
                var cell = arrayEl.children[pointers[name]];
                if (cell) cell.setAttribute('data-ptr-tone', String(order % 4));
            });
        }

        function ensurePointers(names) {
            var current = Array.prototype.map.call(pointerEl.children, function (chip) {
                return chip.getAttribute('data-ptr');
            });
            if (current.join('|') === names.join('|')) return;

            pointerEl.innerHTML = '';
            names.forEach(function (name, order) {
                var chip = document.createElement('span');
                chip.className = 'algo-pointer';
                chip.setAttribute('data-ptr', name);
                chip.setAttribute('data-tone', String(order % 4));
                chip.textContent = name;
                pointerEl.appendChild(chip);
            });
        }

        function renderPointers(pointers) {
            pointers = pointers || {};
            var names = Object.keys(pointers);
            ensurePointers(names);

            names.forEach(function (name, order) {
                var cell = arrayEl.children[pointers[name]];
                var chip = pointerEl.children[order];
                if (cell && chip) {
                    chip.style.left = (cell.offsetLeft + cell.offsetWidth / 2) + 'px';
                }
            });
        }

        var lastMapKey = null;
        var lastMapRows = [];

        function renderMap(rows, hit) {
            rows = rows || [];
            var key = JSON.stringify(rows);

            if (key === lastMapKey) {
                markMapHit(hit);
                return;
            }

            mapEmptyEl.hidden = rows.length > 0;
            mapEl.hidden = rows.length === 0;

            var grew = rows.length === lastMapRows.length + 1 &&
                JSON.stringify(rows.slice(0, -1)) === JSON.stringify(lastMapRows);

            mapEl.innerHTML = rows.map(function (row) {
                return '<div class="algo-map__row" data-key="' + esc(row[0]) + '">' +
                    '<span class="algo-map__k">' + esc(row[0]) + '</span>' +
                    '<span class="algo-map__v">' + esc(row[1]) + '</span>' +
                '</div>';
            }).join('');

            if (grew && mapEl.lastElementChild) {
                mapEl.lastElementChild.classList.add('is-new');
            }

            lastMapKey = key;
            lastMapRows = rows.slice();
            markMapHit(hit);
        }

        function markMapHit(hit) {
            Array.prototype.forEach.call(mapEl.children, function (row) {
                var isHit = hit !== undefined && hit !== null &&
                    row.getAttribute('data-key') === String(hit);
                row.classList.toggle('is-hit', isHit);
            });
        }

        function paintCode(frame, index) {
            var visited = {};
            for (var i = 0; i <= index; i++) visited[frames[i].line] = true;

            Array.prototype.forEach.call(codeLines, function (lineEl) {
                var no = Number(lineEl.getAttribute('data-line'));
                lineEl.classList.toggle('is-current', no === frame.line);
                lineEl.classList.toggle('is-visited', !!visited[no] && no !== frame.line);
            });
        }

        function paintAnnotation(frame) {
            var hasNeed = frame.need !== undefined && frame.need !== null;
            needEl.hidden = !hasNeed;
            if (hasNeed) needEl.textContent = '需要 ' + frame.need;

            var hasResult = Array.isArray(frame.result) && frame.result.length > 0;
            resultEl.hidden = !hasResult;
            if (hasResult) resultValueEl.textContent = '[' + frame.result.join(', ') + ']';
        }

        /* ---------- 播放状态 ---------- */

        var index = 0;
        var playing = false;
        var speedIndex = 1;
        var timer = null;

        function syncPlayButton() {
            playBtn.innerHTML = playing ? ICONS.pause : ICONS.play;
            playBtn.setAttribute('aria-label', playing ? '暂停' : '播放');
            root.classList.toggle('is-playing', playing);
        }

        function go(next) {
            index = Math.max(0, Math.min(frames.length - 1, next));
            var frame = frames[index];

            renderArray(frame.array);
            paintCells(frame);
            renderPointers(frame.pointers);
            renderMap(frame.map, frame.mapHit);
            paintAnnotation(frame);
            paintCode(frame, index);

            noteEl.textContent = frame.caption || '';
            counterEl.textContent = (index + 1) + ' / ' + frames.length;
            fillEl.style.width = ((index + 1) / frames.length * 100) + '%';
            progressEl.setAttribute('aria-valuenow', String(index + 1));

            root.setAttribute('data-tone', frame.tone || 'info');

            // 单步 / 拖进度也算「开始过了」，遮罩该收起来
            if (index > 0) root.classList.add('is-started');
        }

        function schedule() {
            window.clearTimeout(timer);
            if (!playing) return;

            var frame = frames[index];
            var wait = Math.max(280, (frame.duration || spec.duration || DEFAULT_MS) / SPEEDS[speedIndex]);

            timer = window.setTimeout(function () {
                if (!playing) return;
                if (index >= frames.length - 1) {
                    if (spec.loop) {
                        go(0);
                        schedule();
                    } else {
                        playing = false;
                        syncPlayButton();
                    }
                    return;
                }
                go(index + 1);
                schedule();
            }, wait);
        }

        function play() {
            if (playing) return;
            root.classList.add('is-started');
            if (index >= frames.length - 1) go(0);
            playing = true;
            syncPlayButton();
            schedule();
        }

        function pause() {
            if (!playing) return;
            playing = false;
            window.clearTimeout(timer);
            syncPlayButton();
        }

        function toggle() {
            if (playing) pause();
            else play();
        }

        /* ---------- 事件 ---------- */

        var veil = document.createElement('button');
        veil.type = 'button';
        veil.className = 'algo-veil';
        veil.setAttribute('aria-label', '播放题解动画');
        veil.innerHTML = '<span class="algo-veil__btn">' + ICONS.play + '</span>' +
            '<span>播放 · 共 ' + frames.length + ' 步</span>';
        veil.addEventListener('click', play);
        canvas.appendChild(veil);

        playBtn.addEventListener('click', toggle);

        root.querySelector('[data-act="prev"]').addEventListener('click', function () {
            pause();
            go(index - 1);
        });

        root.querySelector('[data-act="next"]').addEventListener('click', function () {
            pause();
            go(index + 1);
        });

        root.querySelector('[data-act="restart"]').addEventListener('click', function () {
            pause();
            go(0);
            play();
        });

        speedBtn.addEventListener('click', function () {
            speedIndex = (speedIndex + 1) % SPEEDS.length;
            speedBtn.textContent = SPEEDS[speedIndex] + '×';
            if (playing) schedule();
        });

        progressEl.addEventListener('click', function (event) {
            var rect = progressEl.getBoundingClientRect();
            if (!rect.width) return;
            var ratio = (event.clientX - rect.left) / rect.width;
            go(Math.round(ratio * (frames.length - 1)));
            if (playing) schedule();
        });

        root.addEventListener('keydown', function (event) {
            if (event.target.closest('button, a, input, textarea, select')) return;

            switch (event.key) {
                case ' ':
                case 'Spacebar':
                    event.preventDefault();
                    toggle();
                    break;
                case 'ArrowRight':
                    event.preventDefault();
                    pause();
                    go(index + 1);
                    break;
                case 'ArrowLeft':
                    event.preventDefault();
                    pause();
                    go(index - 1);
                    break;
                case 'Home':
                    event.preventDefault();
                    pause();
                    go(0);
                    break;
                case 'End':
                    event.preventDefault();
                    pause();
                    go(frames.length - 1);
                    break;
                default:
                    break;
            }
        });

        // 指针用绝对定位，窗口变化后要重新量一次
        var resizeTimer = null;
        window.addEventListener('resize', function () {
            window.clearTimeout(resizeTimer);
            resizeTimer = window.setTimeout(function () {
                renderPointers(frames[index].pointers);
            }, 120);
        });

        // 滚出视口就暂停，别在后台空转
        if ('IntersectionObserver' in window) {
            new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (!entry.isIntersecting) pause();
                });
            }, { threshold: 0.05 }).observe(root);
        }

        go(0);
        syncPlayButton();

        if (spec.autoplay && !isReducedMotion()) {
            if ('IntersectionObserver' in window) {
                var starter = new IntersectionObserver(function (entries) {
                    entries.forEach(function (entry) {
                        if (entry.isIntersecting) {
                            starter.disconnect();
                            play();
                        }
                    });
                }, { threshold: 0.4 });
                starter.observe(root);
            } else {
                play();
            }
        }
    }

    function initAll() {
        document.querySelectorAll('[data-algo-player]').forEach(initPlayer);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }

    window.__algoPlayerInitAll = initAll;
})();
