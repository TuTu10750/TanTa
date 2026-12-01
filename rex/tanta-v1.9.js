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
  id: 'user.tanta19',
  title: 'Tanta',
  description: '探他直播 · 全站房间（在线可播/已下播）',
  author: 'tanta',
  version: '1.9.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 30,
  site: TANTA13_DEFAULT_BASE,
  iconurl: '',

  modules: [
    {
      id: 'tanta19-live',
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
      id: 'tanta19-resource',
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

async function t13_fetchRooms(base) {
  // 分页拉全站名录（lite，小分片，避免大包/超时）
  var acc = [];
  var page = 1, guard = 0;
  while (guard < 30) {
    var r = null;
    try { r = await Widget.http.get(base + '/rooms_all.json?lite=1&page=' + page + '&size=20', { headers: {} }); } catch (e) { r = null; }
    if (!(r && r.statusCode === 200 && r.data)) break;
    var o; try { o = JSON.parse(String(r.data)); } catch (e) { break; }
    var arr = (o && o.rooms) || [];
    for (var i = 0; i < arr.length; i++) {
      var x = arr[i]; var id = String(x.uid || x.id || x.slot || '');
      if (!id) continue;
      acc.push({ slot: id, title: x.title || '', nickname: '', nums: x.nums || '0', type: x.type || 0, live: !!x.live, age: x.age, url: x.url ? x.url : ('/' + id + '/live.m3u8') });
    }
    if (!o.has_more) break;
    if (!arr.length) break;
    page++; guard++;
  }
  if (acc.length) return acc;
  // 兜底：只在播
  try {
    var r2 = await Widget.http.get(base + '/rooms.json', { headers: {} });
    if (r2 && r2.statusCode === 200 && r2.data) {
      var o2 = JSON.parse(String(r2.data)); var a2 = (o2 && o2.rooms) || [];
      if (a2.length) return a2.map(function (x) { return { slot: String(x.slot || ''), title: '房间 ' + x.slot, nickname: '', nums: '0', type: 0, live: true, url: x.url || ('/' + x.slot + '/live.m3u8'), age: x.age }; });
    }
  } catch (e) {}
  return [];
}

/* ---------------- 模块入口 ---------------- */

async function loadList(params) {
  var p = params || {};
  var base = t13_norm(p.base) || t13_base('');
  var page = parseInt(p.page || '1', 10);
  if (!page || page < 1) page = 1;

  var rooms = await t13_fetchRooms(base);
  if (!rooms.length) {
    var fallback = base + '/live.m3u8';
    var ok = false;
    try {
      var r = await Widget.http.get(fallback, { headers: {} });
      ok = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0);
    } catch (e) {}
    if (!ok) return [];
    return [{
      id: 'tanta-live',
      type: 'detail',
      mediaType: 'movie',
      title: 'Tanta 直播（当前）',
      link: fallback,
      description: 'HLS · 兜底入口',
    }];
  }

  var start = (page - 1) * TANTA13_PAGE_SIZE;
  var slice = rooms.slice(start, start + TANTA13_PAGE_SIZE);
  if (!slice.length) return [];

  var items = [];
  for (var i = 0; i < slice.length; i++) {
    var it = slice[i];
    var slot = it.slot || ('room' + (start + i));
      var url = t13_abs(base, it.url);
      var live = !!it.live;
      var nm = (it.title && String(it.title).length) ? it.title : (it.nickname || ('房间 ' + slot));
      items.push({
        id: 'tanta-' + slot,
        type: 'detail',
        mediaType: 'movie',
        title: nm + (live ? ' · ' + it.nums + '人' : ' · 已下播'),
        link: url,
        description: live ? ('在线 · ' + it.nums + '人' + (it.age !== undefined ? ' · ' + it.age + 's前更新' : '') + (it.type == 2 ? ' · 付费房' : '')) : ('已下播 · ' + it.nums + '人'),
      });
  }
  return items;
}

async function loadDetail(link) {
  var base = t13_base(link);
  var url = (link && /\.m3u8/i.test(String(link))) ? String(link) : (base + '/live.m3u8');
  var live = false;
  try {
    var r = await Widget.http.get(url, { headers: {} });
    live = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0);
  } catch (e) {}
  return {
    id: 'tanta-detail',
    type: 'detail',
    mediaType: 'movie',
    title: 'Tanta 直播',
    link: url,
    description: live ? '在线 · HLS' : '取流端未就绪',
    overview: '地址：' + url,
    videoUrl: live ? url : '',
    duration: 0,
    durationText: '',
  };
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