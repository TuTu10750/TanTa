/**
 * Tanta 预热池 · Rex 模块 v2.6
 *
 * 免费时段：服务器 /rooms.json 返回全部在播房间；点哪个，模块调 /demand，服务器让手机 watcher 取 key、起 ffmpeg。
 * 付费时段：服务器只返回已预热且在出片的房间；点开即播。
 */
var TANTA26_CONFIG = 'https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-pool.json';
var TANTA26_DEFAULT_BASE = '';

function t26_norm(u) {
  if (!u) return '';
  u = String(u).trim();
  if (!/^https?:\/\//i.test(u)) return '';
  return u.replace(/\/+$/, '');
}
function t26_abs(base, u) {
  if (!u) return '';
  if (/^https?:\/\//i.test(u)) return u;
  return t26_norm(base) + (u.charAt(0) === '/' ? u : '/' + u);
}
function t26_json(r) {
  if (!r || r.data === undefined || r.data === null) return null;
  if (typeof r.data === 'object') return r.data;
  try { return JSON.parse(String(r.data)); } catch (e) { return null; }
}
async function t26_config() {
  try {
    var r = await Widget.http.get(TANTA26_CONFIG, { headers: {} });
    if (r && r.statusCode === 200) {
      var j = t26_json(r);
      if (j && t26_norm(j.pool)) return t26_norm(j.pool);
    }
  } catch (e) {}
  try {
    var s = Widget.storage.get('tanta26_pool');
    if (s) {
      var o = JSON.parse(s);
      if (o && t26_norm(o.pool)) return t26_norm(o.pool);
    }
  } catch (e) {}
  return TANTA26_DEFAULT_BASE;
}
function t26_hint(reason) {
  return { id: 'tanta26-hint', type: 'detail', mediaType: 'movie', title: 'Tanta 预热池', link: '', description: String(reason || ''), overview: String(reason || '') };
}
function t26_sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
function t26_streamOf(link) {
  var m = String(link || '').match(/[?&]stream=([^&]*)/);
  if (!m) return '';
  try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
}
function t26_slotOf(link) {
  var m = String(link || '').match(/\/hls\/([^/]+)\//);
  return m ? m[1] : '';
}
function t26_isHls(text) {
  return !!(text && String(text).indexOf('#EXTM3U') >= 0);
}

async function loadList(params) {
  var p = params || {};
  var base = t26_norm(p.base) || await t26_config();
  if (!base) return [t26_hint('预热池地址未配置：rex/tanta-pool.json 的 pool 为空')];
  var j = null;
  try {
    var r = await Widget.http.get(base + '/rooms.json', { headers: {} });
    j = t26_json(r);
  } catch (e) {
    return [t26_hint('连不上预热池：' + base)];
  }
  if (!j) return [t26_hint('预热池返回格式错误')];
  var mode = j.mode || 'free';
  var rooms = j.rooms || [];
  if (!rooms.length) {
    if (j.watcher_age === -1 || j.watcher_age > 120) return [t26_hint('手机 watcher 不在线：请打开 Andarium + 探他 + Termux')];
    if (mode === 'paid') return [t26_hint('付费时段：暂无已预热的在播主播')];
    if (mode === 'warm') return [t26_hint('预热中：关注的主播还没开播')];
    return [t26_hint('免费时段：当前没有在播房间')];
  }
  var items = [];
  for (var i = 0; i < rooms.length; i++) {
    var x = rooms[i] || {};
    var slot = String(x.slot || x.uid || '');
    if (!slot) continue;
    var url = t26_abs(base, x.url || ('/hls/' + slot + '/live.m3u8'));
    var nm = x.title || x.nickname || ('房间 ' + slot);
    var nums = x.nums ? (' · ' + x.nums + '人') : '';
    var tag = mode === 'paid' ? '已预热' : (x.prewarmed ? '已预热' : '点播');
    var link = url + '?slot=' + encodeURIComponent(slot) + '&stream=' + encodeURIComponent(String(x.stream || ''));
    items.push({
      id: 'tanta26-' + slot,
      type: 'detail',
      mediaType: 'movie',
      title: nm + ' · ' + tag + nums,
      link: link,
      description: tag + nums + (x.type == 2 ? ' · 付费房' : '') + (x.demand ? ' · 点开自动拉起' : ''),
    });
  }
  if (!items.length) return [t26_hint(mode === 'paid' ? '暂无已预热的在播主播' : '当前没有可显示的在播房间')];
  return items;
}

async function t26_waitHls(url) {
  for (var i = 0; i < 8; i++) {
    await t26_sleep(1200);
    try {
      var r = await Widget.http.get(url, { headers: {} });
      if (r && r.statusCode === 200 && t26_isHls(r.data)) return true;
    } catch (e) {}
  }
  return false;
}

async function loadDetail(link) {
  var s = String(link || '');
  if (!/^https?:\/\//i.test(s)) return t26_hint('无效的播放地址');
  var base = s.match(/^(https?:\/\/[^\/]+)/i);
  var pool = t26_norm(base ? base[1] : '');
  var slot = t26_slotOf(s);
  var stream = t26_streamOf(s);
  var hls = pool + '/hls/' + slot + '/live.m3u8';
  var ready = false;
  try {
    var r0 = await Widget.http.get(hls, { headers: {} });
    ready = !!(r0 && r0.statusCode === 200 && t26_isHls(r0.data));
  } catch (e) {}
  if (!ready && slot && stream) {
    try { await Widget.http.get(pool + '/demand?slot=' + encodeURIComponent(slot) + '&stream=' + encodeURIComponent(stream), { headers: {} }); } catch (e) {}
    ready = await t26_waitHls(hls);
  }
  return {
    id: 'tanta26-detail', type: 'detail', mediaType: 'movie',
    title: 'Tanta 预热池', link: s,
    description: ready ? '在线 · 可播放' : '未就绪：主播未开播 / 未预热 / 中继忙',
    overview: '地址：' + hls,
    videoUrl: ready ? hls : '',
    duration: 0, durationText: ''
  };
}

async function loadResource(params) {
  var link = '';
  var title = '';
  if (typeof params === 'string') link = params;
  else if (params) { link = params.link || params.url || ''; title = params.title || ''; }
  if (!link || !/^https?:\/\//i.test(String(link))) return [];
  var base = String(link).match(/^(https?:\/\/[^\/]+)/i);
  var pool = t26_norm(base ? base[1] : '');
  var slot = t26_slotOf(link);
  var stream = t26_streamOf(link);
  var hls = pool + '/hls/' + slot + '/live.m3u8';
  var ready = false;
  try {
    var r0 = await Widget.http.get(hls, { headers: {} });
    ready = !!(r0 && r0.statusCode === 200 && t26_isHls(r0.data));
  } catch (e) {}
  if (!ready && slot && stream) {
    try { await Widget.http.get(pool + '/demand?slot=' + encodeURIComponent(slot) + '&stream=' + encodeURIComponent(stream), { headers: {} }); } catch (e) {}
    ready = await t26_waitHls(hls);
  }
  if (!ready) return [{ name: '❌ 未就绪', description: '主播未开播 / 未预热 / 中继忙', url: hls }];
  return [{ name: 'HLS', description: title || '预热池在线', url: hls }];
}

WidgetMetadata = {
  id: 'user.tanta26',
  title: 'Tanta 预热池',
  description: '探他 · 免费点播 / 付费只显示已预热',
  author: 'tanta',
  version: '2.6.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 10,
  site: '',
  iconurl: '',
  modules: [
    {
      id: 'tanta26-pool',
      title: '在播房间',
      description: '免费时段全部在播；付费时段只显示已预热',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadList',
      params: [
        { name: 'base', title: '预热池地址（留空读配置）', type: 'input', value: '' },
      ],
    },
    {
      id: 'tanta26-resource',
      title: '播放资源',
      description: '预热池 HLS',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadResource',
      type: 'stream',
      params: [{ name: 'link', title: '播放链接', type: 'input', value: '' }],
    },
  ],
};
