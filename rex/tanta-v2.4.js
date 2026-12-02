/**
 * 探他（Tanta）Rex 模块 v1.3 —— 在播房间列表（支持分页 + 纯文本兜底）
 *
 * 契约照 ONE 一个 v2.2.0：
 *   列表项 {id,type,mediaType,title,link,description}
 *   详情   {…,videoUrl}
 *   资源   [{name,description,url}]
 *
 * 数据源：沙盒中继 /rooms.json（失败时退回 /rooms.txt）
 */

var TANTA13_DEFAULT_BASE = 'https://include-receptors-crafts-dealer.trycloudflare.com';
var TANTA13_PAGE_SIZE = 10;

WidgetMetadata = {
  id: 'user.tanta24',
  title: 'Tanta',
  description: '探他直播 · 全站房间（在线可播/已下播）',
  author: 'tanta',
  version: '2.4.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 30,
  site: TANTA13_DEFAULT_BASE,
  iconurl: '',

  modules: [
    {
      id: 'tanta24-live',
      title: '在播房间',
      description: '当前正在转流的房间（跟随取流端）',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadList',
      params: [
        { name: 'base', title: '转流地址（可留空）', type: 'input', value: '' },
        { name: 'page', title: '页码', type: 'page' },
      ],
    },
    {
      id: 'tanta24-resource',
      title: '播放资源',
      description: '按需返回对应房间的 HLS 地址',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadResource',
      type: 'stream',
      params: [
        { name: 'link', title: '详情链接', type: 'input', value: '' },
        { name: 'title', title: '标题', type: 'input', value: '' },
      ],
    },
  ],
};

/* ---------------- 工具 ---------------- */

function t13_norm(u) {
  if (!u) return '';
  u = String(u).trim();
  if (!/^https?:\/\//i.test(u)) return '';
  return u.replace(/\/+$/, '');
}

function t13_base(link) {
  var fromLink = '';
  if (link && /^https?:\/\//i.test(String(link))) {
    var m = String(link).match(/^(https?:\/\/[^\/]+)/i);
    if (m && /trycloudflare\.com|ngrok|localhost|127\.0\.0\.1/i.test(m[1])) {
      fromLink = m[1];
    }
  }
  var fromStore = '';
  try {
    var raw = Widget.storage.get('tanta13_base') || '';
    if (raw) {
      var o = JSON.parse(raw);
      fromStore = t13_norm(o && (o.url || o.base));
    }
  } catch (e) {}
  return t13_norm(fromLink) || fromStore || TANTA13_DEFAULT_BASE;
}

function t13_abs(base, url) {
  if (!url) return '';
  if (/^https?:\/\//i.test(url)) return url;
  return t13_norm(base) + (url.charAt(0) === '/' ? url : '/' + url);
}

var t13_diag = '';

function t13_j(r) {
  if (!r || r.data === undefined || r.data === null) return null;
  if (typeof r.data === 'object') return r.data;
  try { return JSON.parse(String(r.data)); } catch (e) { return null; }
}

async function t13_getConfig(base) {
  var GH = 'https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-relays.json';
  try {
    var r = await Widget.http.get(GH, { headers: {} });
    if (r && r.statusCode === 200) { var _j = t13_j(r); if (_j) return _j; }
  } catch (e) {}
  try {
    var r2 = await Widget.http.get(base + '/tanta-relays.json', { headers: {} });
    if (r2 && r2.statusCode === 200) { var _j2 = t13_j(r2); if (_j2) return _j2; }
  } catch (e) {}
  return null;
}

function t13_hint(reason) {
  return { id: 'tanta-hint', type: 'detail', mediaType: 'movie', title: 'Tanta · 取数失败', link: '', description: String(reason || '未知'), overview: String(reason || '未知') };
}

async function t13_liveSmall(base) {
  var out = [];
  try {
    var r = await Widget.http.get(base + '/rooms.json', { headers: {} });
    if (r && r.statusCode === 200 && r.data) {
      var o = t13_j(r); var arr = (o && o.rooms) || [];
      for (var i = 0; i < arr.length; i++) {
        var x = arr[i]; var sl = String(x.slot || ''); if (!sl) continue;
        out.push({ id: 'tanta-' + sl, type: 'detail', mediaType: 'movie', title: '房间 ' + sl + ' · 在播', link: t13_abs(base, x.url || ('/' + sl + '/live.m3u8')), description: '在线（实时在播）' });
      }
    }
  } catch (e) {}
  return out;
}

async function t13_fetchRooms(base) {
  t13_diag = '';
  try {
    var rs = await Widget.http.get(base + '/rooms_all.json?lite=1', { headers: {} });
    var os = t13_j(rs);
    if (os && os.rooms && os.rooms.length) {
      var out1 = [];
      for (var j = 0; j < os.rooms.length; j++) {
        var y = os.rooms[j]; var idy = String(y.uid || y.id || y.slot || '');
        if (!idy) continue;
        out1.push({ slot: idy, title: y.title || '', nickname: '', nums: y.nums || '0', type: y.type || 0, live: !!y.live, age: y.age, stream: y.stream || '', url: y.url ? y.url : ('/' + idy + '/live.m3u8') });
      }
      if (out1.length) return out1;
    }
  } catch (e) {}
  var acc = [], page = 1, guard = 0;
  while (guard < 40) {
    var r = null;
    try { r = await Widget.http.get(base + '/allp/' + page + '.json', { headers: {} }); }
    catch (e) { if (!t13_diag) t13_diag = 'allp/' + page + ' 网络异常'; break; }
    if (!r) { if (!t13_diag) t13_diag = 'allp/' + page + ' 无响应'; break; }
    if (r.statusCode !== 200) { if (!t13_diag) t13_diag = 'allp/' + page + ' HTTP ' + r.statusCode; break; }
    var o = null;
    o = t13_j(r);
    if (!o) { if (!t13_diag) t13_diag = 'allp/' + page + ' JSON 解析失败'; break; }
    var arr = (o && o.rooms) || [];
    for (var i = 0; i < arr.length; i++) {
      var x = arr[i]; var id = String(x.uid || x.id || x.slot || '');
      if (!id) continue;
      acc.push({ slot: id, title: x.title || '', nickname: '', nums: x.nums || '0', type: x.type || 0, live: !!x.live, age: x.age, stream: x.stream || '', url: x.url ? x.url : ('/' + id + '/live.m3u8') });
    }
    if (!o.has_more) break;
    if (!arr.length) break;
    page++; guard++;
  }
  if (!acc.length && !t13_diag) t13_diag = '名录为空（sync 没跑过？）';
  return acc;
}

/* ---------------- 模块入口 ---------------- */

async function loadList(params) {
  var p = params || {};
  var base = t13_norm(p.base) || t13_base('');
  try {
    var _cfg = await t13_getConfig(base);
    if (_cfg && _cfg.primary) { var _pb = t13_norm(_cfg.primary); if (_pb) base = _pb; }
  } catch (e) {}
  var page = parseInt(p.page || '1', 10);
  if (!page || page < 1) page = 1;

  var rooms = await t13_fetchRooms(base);
  if (!rooms.length) {
    var liveItems = await t13_liveSmall(base);
    var hint = t13_hint(t13_diag);
    if (liveItems.length) { liveItems.unshift(hint); return liveItems; }
    return [hint];
  }

  var start = (page - 1) * TANTA13_PAGE_SIZE;
  var slice = rooms.slice(start, start + TANTA13_PAGE_SIZE);
  if (!slice.length) return [];

  var items = [];
  for (var i = 0; i < slice.length; i++) {
    var it = slice[i];
    var slot = it.slot || ('room' + (start + i));
      var live = !!it.live;
      var url = live ? t13_abs(base, it.url) : '';
      var link = live ? url : (base + '/__offline__/' + slot + '?stream=' + encodeURIComponent(it.stream || ''));
      var nm = (it.title && String(it.title).length) ? it.title : (it.nickname || ('房间 ' + slot));
      items.push({
        id: 'tanta-' + slot,
        type: 'detail',
        mediaType: 'movie',
        title: nm + (live ? ' · ' + it.nums + '人' : ' · 未拉取'),
        link: link,
        description: live ? ('在线 · ' + it.nums + '人' + (it.type == 2 ? ' · 付费房' : '')) : '未拉取 · 免费时段点我拉起（3–8 秒）',
      });
  }
  return items;
}

function t13_sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

async function loadDetail(link) {
  var s0 = String(link || '');
  var base = t13_base(s0);
  if (s0.indexOf('__offline__/') >= 0) {
    var rest = s0.split('__offline__/')[1] || '';
    var uid = rest.split('?')[0];
    var mq = rest.match(/[?&]stream=([^&]*)/); var stm = '';
    if (mq) { try { stm = decodeURIComponent(mq[1]); } catch (e) { stm = mq[1]; } }
    var m3u8 = base + '/' + uid + '/live.m3u8';
    var tried = 0;
    if (stm) {
      try { await Widget.http.get(base + '/demand?uid=' + encodeURIComponent(uid) + '&stream=' + encodeURIComponent(stm), { headers: {} }); } catch (e) {}
      for (var k = 0; k < 6; k++) {
        await t13_sleep(1600);
        var ok = false;
        try { var rr = await Widget.http.get(m3u8, { headers: {} }); ok = !!(rr && rr.statusCode === 200 && rr.data && String(rr.data).indexOf('#EXTM3U') >= 0); } catch (e) {}
        tried++;
        if (ok) return { id: 'tanta-detail', type: 'detail', mediaType: 'movie', title: 'Tanta 直播', link: m3u8, description: '已按需拉起 · 在线', overview: '地址：' + m3u8, videoUrl: m3u8, duration: 0, durationText: '' };
      }
    }
    return { id: 'tanta-off-' + uid, type: 'detail', mediaType: 'movie', title: '房间 ' + uid + ' · 未拉取', link: s0, description: '拉起失败（试了' + tried + '次）：锁内无新key / 主播已下播 / 中继忙', overview: '免费时段点它会即时拉起；锁内只能看已预热的池内房。', videoUrl: '', duration: 0, durationText: '' };
  }
  var url = (s0 && /\.m3u8/i.test(s0)) ? s0 : (base + '/live.m3u8');
  var live = false;
  try { var r = await Widget.http.get(url, { headers: {} }); live = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0); } catch (e) {}
  return { id: 'tanta-detail', type: 'detail', mediaType: 'movie', title: 'Tanta 直播', link: url, description: live ? '在线 · HLS' : '未就绪/已下播', overview: '地址：' + url, videoUrl: live ? url : '', duration: 0, durationText: '' };
}

async function loadResource(params) {
  var link = '';
  var title = '';
  if (typeof params === 'string') {
    link = params;
  } else if (params) {
    link = params.link || params.url || '';
    title = params.title || '';
  }

  if (link && !/^https?:\/\//i.test(link) && !/tanta|trycloudflare|ngrok/i.test(link)) {
    return [];
  }
  if (String(link).indexOf('__offline__/') >= 0) return [];

  var base = t13_base(link);
  var url = (link && /\.m3u8/i.test(String(link))) ? String(link) : (base + '/live.m3u8');

  if (!/\.m3u8/i.test(String(link))) {
    // 只有 slot 没有完整 URL 时，按 slot 拼
    var m = String(link).match(/([0-9]{3,})/);
    if (m) url = base + '/' + m[1] + '/live.m3u8';
  }

  var live = false;
  try {
    var r = await Widget.http.get(url, { headers: {} });
    live = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0);
  } catch (e) {}

  if (!live) {
    return [{
      name: '❌ 取流端未就绪',
      description: '该房间可能已下播，或隧道地址已变',
      url: url,
    }];
  }
  return [{ name: 'HLS', description: title ? title : '默认', url: url }];
}