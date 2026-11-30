/**
 * 探他（Tanta）Rex 模块 v1.2 —— 列出当前在播的转流房间
 *
 * 契约照 ONE 一个 v2.2.0：
 *   列表项 {id,type,mediaType,title,link,description}
 *   详情   {…,videoUrl}
 *   资源   [{name,description,url}]
 *
 * 数据源：沙盒中继的 /rooms.json（只包含最近 30 秒内仍在写切片的房间）
 */

var TANTA12_DEFAULT_BASE = 'https://include-receptors-crafts-dealer.trycloudflare.com';

WidgetMetadata = {
  id: 'user.tanta12',
  title: 'Tanta',
  description: '探他直播 · 沙盒转流 HLS（在播房间列表）',
  author: 'tanta',
  version: '1.2.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 30,
  site: TANTA12_DEFAULT_BASE,
  iconurl: '',

  modules: [
    {
      id: 'tanta12-live',
      title: '在播房间',
      description: '当前正在转流的房间（跟随取流端）',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadList',
      params: [
        { name: 'base', title: '转流地址（可留空）', type: 'input', value: '' },
      ],
    },
    {
      id: 'tanta12-resource',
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

function t12_norm(u) {
  if (!u) return '';
  u = String(u).trim();
  if (!/^https?:\/\//i.test(u)) return '';
  return u.replace(/\/+$/, '');
}

function t12_base(link) {
  var fromLink = '';
  if (link && /^https?:\/\//i.test(String(link))) {
    var m = String(link).match(/^(https?:\/\/[^\/]+)/i);
    if (m && /trycloudflare\.com|ngrok|localhost|127\.0\.0\.1/i.test(m[1])) {
      fromLink = m[1];
    }
  }
  var fromStore = '';
  try {
    var raw = Widget.storage.get('tanta12_base') || '';
    if (raw) {
      var o = JSON.parse(raw);
      fromStore = t12_norm(o && (o.url || o.base));
    }
  } catch (e) {}
  return t12_norm(fromLink) || fromStore || TANTA12_DEFAULT_BASE;
}

function t12_abs(base, url) {
  if (!url) return '';
  if (/^https?:\/\//i.test(url)) return url;
  return t12_norm(base) + (url.charAt(0) === '/' ? url : '/' + url);
}

async function t12_alive(url) {
  try {
    var r = await Widget.http.get(url, { headers: {} });
    if (!r || r.statusCode !== 200 || !r.data) return false;
    return String(r.data).indexOf('#EXTM3U') >= 0;
  } catch (e) {
    return false;
  }
}

/* ---------------- 模块入口 ---------------- */

async function loadList(params) {
  var p = params || {};
  var base = t12_norm(p.base) || t12_base('');

  var rooms = [];
  try {
    var r = await Widget.http.get(base + '/rooms.json', { headers: {} });
    if (r && r.statusCode === 200 && r.data) {
      var obj = JSON.parse(r.data);
      rooms = (obj && obj.rooms) || [];
    }
  } catch (e) {
    rooms = [];
  }

  if (!rooms.length) {
    // 兜底：直接试默认那一路
    var fallback = base + '/live.m3u8';
    if (await t12_alive(fallback)) {
      return [
        {
          id: 'tanta-live',
          type: 'detail',
          mediaType: 'movie',
          title: 'Tanta 直播（当前）',
          link: fallback,
          description: 'HLS · 兜底入口',
        },
      ];
    }
    return [];
  }

  var items = [];
  for (var i = 0; i < rooms.length; i++) {
    var it = rooms[i] || {};
    var slot = it.slot || ('room' + i);
    var url = t12_abs(base, it.url || ('/' + slot + '/live.m3u8'));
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
  var base = t12_base(link);
  var url = '';
  if (link && /\.m3u8/i.test(String(link))) {
    url = String(link);
  } else {
    url = base + '/live.m3u8';
  }
  var live = await t12_alive(url);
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

  var base = t12_base(link);
  var url = (link && /\.m3u8/i.test(String(link))) ? String(link) : (base + '/live.m3u8');
  var live = await t12_alive(url);
  if (!live) {
    return [
      {
        name: '❌ 取流端未就绪',
        description: '该房间可能已下播，或隧道地址已变',
        url: url,
      },
    ];
  }
  return [{ name: 'HLS', description: title ? title : '默认', url: url }];
}