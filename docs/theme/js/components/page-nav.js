/**
 * 顶栏小按钮：回到上一页 / 回到首页
 * 上一页用浏览器历史；直接打开、没有历史时回首页。
 */

(function () {
    'use strict';

    if (window.__pageNavBooted) return;
    window.__pageNavBooted = true;

    var back = document.querySelector('[data-page-back]');
    var home = document.querySelector('[data-page-home]');
    if (!back) return;

    back.addEventListener('click', function () {
        if (window.history.length > 1) {
            window.history.back();
        } else if (home && home.href) {
            window.location.href = home.href;
        } else {
            window.location.href = '/';
        }
    });
})();
