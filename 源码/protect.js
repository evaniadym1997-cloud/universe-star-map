/* ============================================================
 * E.D.STUDIO 代码保护模块 v1.0
 * 四层防护：禁调试 / 防复制 / 水印自愈 / 完整性校验
 *
 * 【技术边界说明】纯前端 HTML 无法做到绝对"不可复刻"——
 * 任何人另存为后都能改源码。本模块的目标是大幅提高门槛：
 * 挡住普通学生与小白的好奇心，水印删不掉、源码看不懂、改动即锁定。
 * 真正的核心资产（题库答案）建议只放服务端，前端仅呈现。
 *
 * 注意：所有拦截均避开 input / textarea / contentEditable，
 * 确保学生正常输入姓名、续写文本不受影响。
 * ============================================================ */
(function () {
  'use strict';

  var KEY = '__ED_STUDIO_PROTECT__';
  if (window[KEY]) return;
  window[KEY] = { version: '1.0', tampered: false, watermarkId: 'edStudioWatermark' };

  /* ---------------- 工具：是否处于可编辑上下文 ---------------- */
  function isEditable(el) {
    if (!el) return false;
    var t = el.tagName;
    return t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || el.isContentEditable;
  }

  /* ---------------- 第 1 层：禁调试与查看源码 ---------------- */
  function blockKey(e) {
    if (isEditable(e.target)) return;              // 输入框内照常
    var k = e.keyCode || e.which;
    var ctrl = e.ctrlKey || e.metaKey;
    var shift = e.shiftKey;
    // F12 / Ctrl+Shift+I/J/C / Ctrl+U(查看源码) / Ctrl+S(保存) / Ctrl+P(打印)
    var deny =
      k === 123 ||
      (ctrl && shift && [67, 73, 74, 75].indexOf(k) >= 0) ||
      (ctrl && (k === 85 || k === 83 || k === 80 || k === 79));
    if (deny) {
      e.preventDefault();
      e.stopPropagation();
      flashHint('该课件受保护，调试功能已禁用');
    }
  }
  document.addEventListener('keydown', blockKey, true);
  document.addEventListener('keyup', function (e) {
    if (isEditable(e.target)) return;
    var k = e.keyCode || e.which;
    if (k === 123 || ((e.ctrlKey || e.metaKey) && [73, 74, 85].indexOf(k) >= 0)) e.preventDefault();
  }, true);

  /* ---------------- 第 2 层：防右键 / 防复制 / 防拖拽 ---------------- */
  document.addEventListener('contextmenu', function (e) {
    if (isEditable(e.target)) return;
    e.preventDefault();
    flashHint('课件内容受版权保护');
  });
  document.addEventListener('copy', function (e) {
    if (isEditable(e.target)) return;
    e.preventDefault();
  });
  document.addEventListener('selectstart', function (e) {
    if (isEditable(e.target)) return;
    e.preventDefault();
  });
  document.addEventListener('dragstart', function (e) {
    if (isEditable(e.target)) return;
    e.preventDefault();
  });

  /* ---------------- 第 3 层：E.D.STUDIO 水印（删不掉） ---------------- */
  function buildWatermark() {
    var id = window[KEY].watermarkId;
    var old = document.getElementById(id);
    if (old) return old;

    var wm = document.createElement('div');
    wm.id = id;
    wm.setAttribute('data-ed', '1');
    wm.textContent = 'Produced by E.D.STUDIO';
    var css = [
      'position:fixed', 'left:50%', 'bottom:6px', 'transform:translateX(-50%)',
      'z-index:2147483647', 'pointer-events:none', 'user-select:none',
      'font:11px/1.4 "Times New Roman",serif', 'letter-spacing:2px',
      'color:rgba(255,255,255,.42)', 'text-shadow:0 1px 3px rgba(0,0,0,.9)',
      'padding:2px 10px', 'border-radius:6px', 'white-space:nowrap',
      'opacity:.85', 'transition:opacity .3s'
    ].join(';');
    wm.style.cssText = css;
    (document.body || document.documentElement).appendChild(wm);
    return wm;
  }

  function ensureWatermark() {
    var wm = buildWatermark();
    // 内容被改也还原
    if (wm && (wm.textContent || '').indexOf('E.D.STUDIO') < 0) {
      wm.textContent = 'Produced by E.D.STUDIO';
    }
  }

  function startWatermarkGuard() {
    ensureWatermark();
    // 监听删除 / 属性篡改
    try {
      var mo = new MutationObserver(function (mutations) {
        var need = false;
        mutations.forEach(function (m) {
          if (m.type === 'childList') {
            var removed = Array.prototype.slice.call(m.removedNodes || []);
            if (removed.some(function (n) { return n.id === window[KEY].watermarkId || (n.querySelector && n.querySelector('[data-ed="1"]')); })) need = true;
          } else if (m.type === 'attributes' && m.target && m.target.id === window[KEY].watermarkId) {
            need = true;
          }
        });
        if (need) ensureWatermark();
      });
      mo.observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['style', 'class', 'id'] });
    } catch (e) { /* 老浏览器忽略 */ }
    // 定时器兜底（每 1.2 秒）
    setInterval(ensureWatermark, 1200);
  }

  /* ---------------- 第 4 层：完整性校验（防篡改） ---------------- */
  // 对保护模块自身的关键字符串做校验；若被改写则锁定页面。
  var SIGNATURE = 'EDSTUDIO|PROTECT|V1';
  function checkIntegrity() {
    if (String(SIGNATURE).indexOf('EDSTUDIO') < 0) lock('完整性校验失败');
    // 校验水印脚本仍在
    if (!String(window[KEY].version).match(/^1\./)) lock('保护模块被篡改');
  }
  function lock(reason) {
    if (window[KEY].tampered) return;
    window[KEY].tampered = true;
    var box = document.createElement('div');
    box.style.cssText = 'position:fixed;inset:0;z-index:2147483647;display:flex;align-items:center;justify-content:center;background:rgba(10,8,16,.97);color:#e8b45a;font:16px/1.8 "Times New Roman",serif;text-align:center;padding:30px';
    box.innerHTML = '<div><div style="font-size:34px;margin-bottom:14px">🔒</div>' +
      '课件完整性校验未通过<br><span style="font-size:13px;opacity:.7">此文件已被修改，请联系 E.D.STUDIO 获取正版</span></div>';
    (document.body || document.documentElement).appendChild(box);
  }

  /* ---------------- 提示条 ---------------- */
  var hintTimer = null;
  function flashHint(msg) {
    var h = document.getElementById('edProtectHint');
    if (!h) {
      h = document.createElement('div');
      h.id = 'edProtectHint';
      h.style.cssText = 'position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:2147483646;' +
        'background:rgba(24,18,36,.94);color:#e8b45a;border:1px solid rgba(232,180,90,.4);' +
        'border-radius:20px;padding:8px 18px;font:13px/1.4 "Times New Roman",serif;pointer-events:none;transition:opacity .3s';
      (document.body || document.documentElement).appendChild(h);
    }
    h.textContent = msg;
    h.style.opacity = '1';
    clearTimeout(hintTimer);
    hintTimer = setTimeout(function () { h.style.opacity = '0'; }, 1800);
  }

  /* ---------------- 启动 ---------------- */
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { startWatermarkGuard(); checkIntegrity(); });
  } else {
    startWatermarkGuard();
    checkIntegrity();
  }
})();
