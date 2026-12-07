/**
 * 通用图解播放器：树 / 链表 / 图
 * 场景 SVG 在构建期生成，运行期只切换高亮和字幕。
 */
(function () {
    'use strict';

    if (window.__scenePlayerBooted) return;
    window.__scenePlayerBooted = true;

    var SPEEDS = [0.75, 1, 1.25, 1.5, 2];
    var DEFAULT_MS = 1500;
    var ICONS = {
        play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8 5v14l11-7z"/></svg>',
        pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 5h3.2v14H7zm6.8 0H17v14h-3.2z"/></svg>'
    };

    function edgeKey(a, b) {
        return [String(a), String(b)].sort().join('|');
    }

    function boardLabelNode(el) {
        if (!el) return null;
        if (el.classList.contains('board-label')) return el;
        return el.querySelector('.board-box__label');
    }

    function reduced() {
        return !!(window.matchMedia &&
            window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    }

    function init(root) {
        if (root.getAttribute('data-scene-ready') === '1') return;
        var specNode = root.querySelector('[data-scene-spec]');
        if (!specNode) return;

        var spec;
        try {
            spec = JSON.parse(specNode.textContent || '{}');
        } catch (err) {
            console.warn('[scene-player] 数据解析失败', err);
            return;
        }

        var frames = spec.frames || [];
        if (!frames.length) return;
        root.setAttribute('data-scene-ready', '1');

        var canvas = root.querySelector('[data-scene-canvas]');
        var noteEl = root.querySelector('[data-note]');
        var counterEl = root.querySelector('[data-counter]');
        var fillEl = root.querySelector('[data-fill]');
        var progressEl = root.querySelector('[data-act="seek"]');
        var playBtn = root.querySelector('[data-act="toggle"]');
        var speedBtn = root.querySelector('[data-act="speed"]');
        var prevBtn = root.querySelector('[data-act="prev"]');
        var nextBtn = root.querySelector('[data-act="next"]');
        var restartBtn = root.querySelector('[data-act="restart"]');
        var nodeEls = Array.prototype.slice.call(root.querySelectorAll('.scene-node'));
        var edgeEls = Array.prototype.slice.call(root.querySelectorAll('.scene-edge'));
        var boardMode = root.hasAttribute('data-board-player');
        var boardItems = Array.prototype.slice.call(root.querySelectorAll('[data-board-item]'));
        // 每帧可以覆盖 box / label 的文字；先记下构建期的原始文字，渲染时先还原再覆盖
        var boardTextDefaults = {};
        boardItems.forEach(function (el) {
            var node = boardLabelNode(el);
            if (node) boardTextDefaults[el.getAttribute('data-board-item')] = node.textContent;
        });
        var codeEls = Array.prototype.slice.call(root.querySelectorAll('[data-code-line]'));
        var boardSvg = root.querySelector('svg');
        var boardCamera = root.querySelector('[data-board-camera]');
        var zoomValue = root.querySelector('[data-zoom]');
        var baseView = {
            x: 0,
            y: 0,
            width: Number(spec.width) || 1000,
            height: Number(spec.height) || 600
        };
        var currentView = {
            x: baseView.x,
            y: baseView.y,
            width: baseView.width,
            height: baseView.height
        };
        var cameraFrame = null;

        var index = 0;
        var playing = false;
        var speedIndex = 1;
        var timer = null;
        var visitedState = [];

        function clearErrorBadges() {
            if (!boardSvg) return;
            Array.prototype.forEach.call(boardSvg.querySelectorAll('[data-board-error]'), function (el) {
                el.remove();
            });
        }

        function renderErrorBadges(ids) {
            clearErrorBadges();
            if (!boardSvg || !ids.length) return;
            ids.forEach(function (id) {
                var el = root.querySelector('[data-board-item="' + id + '"]');
                if (!el) return;
                var x, y;
                if (el.tagName.toLowerCase() === 'path' &&
                    typeof el.getPointAtLength === 'function') {
                    var point = el.getPointAtLength(el.getTotalLength() / 2);
                    x = point.x + 9;
                    y = point.y - 8;
                } else {
                    var box = el.getBBox();
                    x = box.x + box.width - 2;
                    y = box.y + 14;
                }
                var badge = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                badge.setAttribute('class', 'board-error-badge');
                badge.setAttribute('x', x);
                badge.setAttribute('y', y);
                badge.setAttribute('text-anchor', 'middle');
                badge.setAttribute('aria-hidden', 'true');
                badge.setAttribute('data-board-error', '1');
                badge.textContent = '✕';
                boardSvg.appendChild(badge);
            });
        }

        function setViewBox(view) {
            if (!boardSvg) return;
            boardSvg.setAttribute('viewBox',
                view.x + ' ' + view.y + ' ' + view.width + ' ' + view.height);
            if (zoomValue) {
                zoomValue.textContent = Math.round(baseView.width / view.width * 100) + '%';
            }
        }

        function animateView(next) {
            if (!boardSvg) return;
            if (reduced()) {
                currentView = next;
                setViewBox(next);
                return;
            }
            if (cameraFrame) cancelAnimationFrame(cameraFrame);
            var from = {
                x: currentView.x,
                y: currentView.y,
                width: currentView.width,
                height: currentView.height
            };
            var started = performance.now();
            var duration = 260;
            function step(now) {
                var p = Math.min(1, (now - started) / duration);
                var e = 1 - Math.pow(1 - p, 3);
                currentView = {
                    x: from.x + (next.x - from.x) * e,
                    y: from.y + (next.y - from.y) * e,
                    width: from.width + (next.width - from.width) * e,
                    height: from.height + (next.height - from.height) * e
                };
                setViewBox(currentView);
                if (p < 1) cameraFrame = requestAnimationFrame(step);
            }
            cameraFrame = requestAnimationFrame(step);
        }

        function applyView(next, animate) {
            if (animate) animateView(next);
            else {
                currentView = next;
                setViewBox(next);
            }
        }

        function fitFocus(frame) {
            if (!boardSvg) return;
            if (frame.camera) {
                var cam = frame.camera;
                applyView({
                    x: Number(cam.x) || 0,
                    y: Number(cam.y) || 0,
                    width: Number(cam.width) || baseView.width,
                    height: Number(cam.height) || baseView.height
                }, true);
                return;
            }

            var ids = (frame.focus || []).concat(frame.error || []);
            if (!ids.length) {
                applyView(baseView, true);
                return;
            }

            var box = null;
            ids.forEach(function (id) {
                var el = root.querySelector('[data-board-item="' + id + '"]');
                if (!el) return;
                var b = el.getBBox();
                if (!box) {
                    box = { x: b.x, y: b.y, width: b.width, height: b.height };
                } else {
                    var x1 = Math.min(box.x, b.x);
                    var y1 = Math.min(box.y, b.y);
                    var x2 = Math.max(box.x + box.width, b.x + b.width);
                    var y2 = Math.max(box.y + box.height, b.y + b.height);
                    box = { x: x1, y: y1, width: x2 - x1, height: y2 - y1 };
                }
            });
            if (!box) return;

            var pad = 70;
            var width = box.width + pad * 2;
            var height = box.height + pad * 2;
            var aspect = baseView.width / baseView.height;
            if (width / height < aspect) width = height * aspect;
            else height = width / aspect;

            var maxZoomWidth = baseView.width / 2.6;
            if (width < maxZoomWidth) {
                width = maxZoomWidth;
                height = width / aspect;
            }

            var cx = box.x + box.width / 2;
            var cy = box.y + box.height / 2;
            applyView({
                x: cx - width / 2,
                y: cy - height / 2,
                width: width,
                height: height
            }, true);
        }

        function zoomBy(factor) {
            var next = {
                x: currentView.x,
                y: currentView.y,
                width: currentView.width / factor,
                height: currentView.height / factor
            };
            var maxZoomWidth = baseView.width / 2.6;
            var minZoomWidth = baseView.width * 1.2;
            if (next.width < maxZoomWidth) return;
            if (next.width > minZoomWidth) return;
            var cx = currentView.x + currentView.width / 2;
            var cy = currentView.y + currentView.height / 2;
            next.x = cx - next.width / 2;
            next.y = cy - next.height / 2;
            applyView(next, false);
        }

        function render(frame) {
            if (boardMode) {
                var focus = frame.focus || [];
                var error = frame.error || [];
                var overrides = frame.set || null;
                boardItems.forEach(function (el) {
                    var id = el.getAttribute('data-board-item');
                    el.classList.toggle('is-active', focus.indexOf(id) >= 0);
                    el.classList.toggle('is-error', error.indexOf(id) >= 0);
                    var node = boardLabelNode(el);
                    if (!node) return;
                    var base = boardTextDefaults[id];
                    if (base !== undefined && node.textContent !== base) node.textContent = base;
                    if (overrides && Object.prototype.hasOwnProperty.call(overrides, id)) {
                        node.textContent = overrides[id];
                    }
                });
                renderErrorBadges(error);
                var currentLine = Number(frame.line) || 0;
                codeEls.forEach(function (el) {
                    el.classList.toggle('is-current', Number(el.getAttribute('data-line')) === currentLine);
                });
                fitFocus(frame);
            } else {
                if (frame.visited !== undefined) visitedState = (frame.visited || []).slice();
                var active = frame.active || [];
                var result = frame.result || [];
                var activeEdges = (frame.edges || []).map(function (pair) {
                    return edgeKey(pair[0], pair[1]);
                });

                nodeEls.forEach(function (el) {
                    var id = el.getAttribute('data-node');
                    el.classList.toggle('is-active', active.indexOf(id) >= 0);
                    el.classList.toggle('is-visited', visitedState.indexOf(id) >= 0);
                    el.classList.toggle('is-result', result.indexOf(id) >= 0);
                });

                edgeEls.forEach(function (el) {
                    el.classList.toggle('is-active', activeEdges.indexOf(el.getAttribute('data-edge')) >= 0);
                });
            }

            noteEl.textContent = frame.caption || '';
            counterEl.textContent = (index + 1) + ' / ' + frames.length;
            fillEl.style.width = ((index + 1) / frames.length * 100) + '%';
            progressEl.setAttribute('aria-valuenow', String(index + 1));
            root.setAttribute('data-tone', frame.tone || 'info');
            if (index > 0) root.classList.add('is-started');
        }

        function syncPlay() {
            playBtn.innerHTML = playing ? ICONS.pause : ICONS.play;
            playBtn.setAttribute('aria-label', playing ? '暂停' : '播放');
            root.classList.toggle('is-playing', playing);
        }

        function go(next) {
            index = Math.max(0, Math.min(frames.length - 1, next));
            render(frames[index]);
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
                        syncPlay();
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
            syncPlay();
            schedule();
        }

        function pause() {
            if (!playing) return;
            playing = false;
            window.clearTimeout(timer);
            syncPlay();
        }

        function toggle() {
            if (playing) pause();
            else play();
        }

        var veil = document.createElement('button');
        veil.type = 'button';
        veil.className = 'algo-veil';
        veil.setAttribute('aria-label', '播放图解');
        veil.innerHTML = '<span class="algo-veil__btn">' + ICONS.play + '</span>' +
            '<span>播放 · 共 ' + frames.length + ' 步</span>';
        veil.addEventListener('click', play);
        canvas.appendChild(veil);

        if (boardMode && boardCamera) {
            var zoomIn = root.querySelector('[data-act="zoom-in"]');
            var zoomOut = root.querySelector('[data-act="zoom-out"]');
            var zoomReset = root.querySelector('[data-act="zoom-reset"]');
            if (zoomIn) zoomIn.addEventListener('click', function () { zoomBy(1.25); });
            if (zoomOut) zoomOut.addEventListener('click', function () { zoomBy(0.8); });
            if (zoomReset) zoomReset.addEventListener('click', function () {
                applyView(baseView, true);
            });
        }

        playBtn.addEventListener('click', toggle);
        prevBtn.addEventListener('click', function () { pause(); go(index - 1); });
        nextBtn.addEventListener('click', function () { pause(); go(index + 1); });
        restartBtn.addEventListener('click', function () { pause(); go(0); play(); });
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

        if ('IntersectionObserver' in window) {
            new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (!entry.isIntersecting) pause();
                });
            }, { threshold: 0.05 }).observe(root);
        }

        go(0);
        syncPlay();

        if (spec.autoplay && !reduced()) {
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
        Array.prototype.forEach.call(document.querySelectorAll('[data-scene-player]'), init);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }

    window.__scenePlayerInitAll = initAll;
})();
