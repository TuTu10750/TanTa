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
  id: 'user.tanta13',
  title: 'Tanta',
  description: '探他直播 · 沙盒转流 HLS（在播房间列表）',
  author: 'tanta',
  version: '1.3.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 30,
  site: TANTA13_DEFAULT_BASE,
  iconurl: '',

  modules: [
    {
      id: 'tanta13-live',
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
      id: 'tanta13-resource',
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
  // 1) JSON
  try {
    var r = await Widget.http.get(base + '/rooms.json', { headers: {} });
    if (r && r.statusCode === 200 && r.data) {
      var obj = JSON.parse(String(r.data));
      var arr = (obj && obj.rooms) || [];
      if (arr.length) {
        return arr.map(function (x) {
          return { slot: String(x.slot || ''), url: x.url || ('/' + x.slot + '/live.m3u8'), age: x.age };
        });
      }
    }
  } catch (e) {}

  // 2) 纯文本兜底：每行 "slot<TAB>/slot/live.m3u8"
  try {
    var r2 = await Widget.http.get(base + '/rooms.txt', { headers: {} });
    if (r2 && r2.statusCode === 200 && r2.data) {
      var lines = String(r2.data).split('\n');
      var out = [];
      for (var i = 0; i < lines.length; i++) {
        var ln = lines[i].replace(/\r/g, '');
        if (!ln) continue;
        var parts = ln.split('\t');
        out.push({ slot: parts[0], url: parts[1] || ('/' + parts[0] + '/live.m3u8'), age: 0 });
      }
      return out;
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
    items.push({
      id: 'tanta-' + slot,
      type: 'detail',
      mediaType: 'movie',
      title: '房间 ' + slot,
      link: url,
      description: 'HLS · 房间 ' + slot + (it.age !== undefined ? ' · ' + it.age + 's 前更新' : ''),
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