/**
 * 探他（Tanta）Rex 模块 v1.6 —— 多中继合一（12/24/24）+ 全站名录 + 已下播标注 + 点击按需
 *
 * 配置：primary 中继根下的 /tanta-relays.json
 *   { "relays":[{"name","url","max"}...], "primary":"https://..." }
 * 逻辑：
 *   1) 拉配置 → 并行拉每台 /rooms.json（池内在播 slot）
 *   2) 拉 primary /rooms_all.json（全站名录）
 *   3) 合并：目录里每个房，若在任一池 → live，指向该中继 m3u8；否则标已下播
 *   4) 某台中继挂掉 → 跳过它，仍显示其余
 */

var TANTA16_BASE = 'https://include-receptors-crafts-dealer.trycloudflare.com';
var TANTA16_PAGE_SIZE = 12;

WidgetMetadata = {
  id: 'user.tanta16',
  title: 'Tanta',
  description: '探他直播 · 多中继合一（全站收录 / 在线可播 / 已下播标注）',
  author: 'tanta',
  version: '1.6.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 15,
  site: TANTA16_BASE,
  iconurl: '',
  modules: [
    {
      id: 'tanta16-live',
      title: '全部房间',
      description: '三台中继合一：在线可播 / 未拉取标已下播',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadList',
      params: [
        { name: 'base', title: '主中继地址（可留空）', type: 'input', value: '' },
        { name: 'page', title: '页码', type: 'page' },
      ],
    },
    {
      id: 'tanta16-resource',
      title: '播放资源',
      description: '返回对应房间的 HLS（仅在线）',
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

function t16_sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
function t16_norm(u) { if (!u) return ''; u = String(u).trim(); return /^https?:\/\//i.test(u) ? u.replace(/\/+$/, '') : ''; }
function t16_base(link) {
  if (link && /^https?:\/\//i.test(String(link))) { var m = String(link).match(/^(https?:\/\/[^\/]+)/i); if (m) return m[1]; }
  return TANTA16_BASE;
}
function t16_abs(base, url) { if (!url) return ''; if (/^https?:\/\//i.test(url)) return url; return t16_norm(base) + (url.charAt(0) === '/' ? url : '/' + url); }

function t16_timeout(ms){ return new Promise(function(res){ setTimeout(function(){ res(null); }, ms); }); }
async function t16_getJSON(url, ms) {
  var t = ms || 4000;
  try {
    var r = await Promise.race([ Widget.http.get(url, { headers: {} }), t16_timeout(t) ]);
    if (r && r.statusCode === 200 && r.data) return JSON.parse(String(r.data));
  } catch (e) {}
  return null;
}

async function t16_relays(base) {
  var cfg = await t16_getJSON(base + '/tanta-relays.json');
  var out = [];
  if (cfg && cfg.relays) {
    for (var i = 0; i < cfg.relays.length; i++) {
      var r = cfg.relays[i];
      if (r && r.url) out.push({ name: r.name || ('r' + i), url: t16_norm(r.url), max: r.max || 24 });
    }
  }
  if (!out.length) out.push({ name: 'primary', url: base, max: 12 });
  return out;
}

/* 并行拉每台 /rooms.json，返回 { slot: relayUrl } */
async function t16_liveMap(relays) {
  var map = {};
  var tasks = relays.map(function (rl) {
    return t16_getJSON(rl.url + '/rooms.json', 2200).then(function (o) {
      var arr = (o && o.rooms) || [];
      arr.forEach(function (x) { if (x && x.slot) map[String(x.slot)] = rl.url; });
    }).catch(function () {});
  });
  await Promise.all(tasks);
  return map;
}

async function t16_fetchAll(base) {
  var relays = await t16_relays(base);
  var liveMap = await t16_liveMap(relays);
  var catalog = await t16_getJSON(base + '/rooms_all.json', 3000);
  var rooms = [];
  var seen = {};
  if (catalog && catalog.rooms) {
    for (var i = 0; i < catalog.rooms.length; i++) {
      var it = catalog.rooms[i];
      var id = String(it.uid || it.id || it.slot || '');
      if (!id) continue;
      seen[id] = true;
      var rbase = liveMap[id] || '';
      var live = !!rbase;
      rooms.push({ id: id, title: it.title || '', nickname: it.nickname || '', nums: it.nums || '0', type: it.type || 0, stream: it.stream || '', live: live, url: live ? (rbase + '/' + id + '/live.m3u8') : '', age: it.age });
    }
  }
  // 池内但不在目录里的，也补上
  for (var s in liveMap) {
    if (!seen[s]) rooms.push({ id: s, title: '房间 ' + s, nickname: '', nums: '0', type: 0, stream: '', live: true, url: liveMap[s] + '/' + s + '/live.m3u8' });
  }
  rooms.sort(function (a, b) { return (b.live ? 1 : 0) - (a.live ? 1 : 0) || (parseInt(b.nums) || 0) - (parseInt(a.nums) || 0); });
  return rooms;
}

async function t16_fallback(base){
  var o = await t16_getJSON(base + '/rooms.json', 2500);
  var arr = (o && o.rooms) || [];
  return arr.map(function(x){ return { id:String(x.slot), title:'房间 '+x.slot, nickname:'', nums:'0', type:0, stream:'', live:true, url:(x.url||('/'+x.slot+'/live.m3u8')), age:x.age }; });
}
async function loadList(params) {
  var p = params || {};
  var base = t16_norm(p.base) || TANTA16_BASE;
  var page = parseInt(p.page || '1', 10);
  if (!page || page < 1) page = 1;
  var rooms = [];
  try { rooms = await t16_fetchAll(base); } catch (e) { rooms = []; }
  if (!rooms.length) { try { rooms = await t16_fallback(base); } catch (e) {} }
  if (!rooms.length) return [];
  var start = (page - 1) * TANTA16_PAGE_SIZE;
  var slice = rooms.slice(start, start + TANTA16_PAGE_SIZE);
  if (!slice.length) return [];
  var items = [];
  for (var i = 0; i < slice.length; i++) {
    var it = slice[i];
    var id = String(it.id);
    var nums = it.nums || '0';
    var title = (it.title && String(it.title).length ? it.title : (it.nickname || ('房间 ' + id)));
    var live = !!it.live;
    items.push({
      id: 'tanta-' + id,
      type: 'detail',
      mediaType: 'movie',
      title: title + (live ? ' · ' + nums + '人' : ' · 已下播'),
      link: live ? it.url : (base + '/__offline__/' + id + '?stream=' + encodeURIComponent(it.stream || '')),
      description: live ? ('在线 · ' + nums + '人' + (it.age !== undefined ? ' · ' + it.age + 's前更新' : '') + (it.type == 2 ? ' · 付费房' : '')) : ('已下播 · ' + nums + '人'),
      thumb: it.thumb || '',
    });
  }
  return items;
}

async function loadDetail(link) {
  var s = String(link || '');
  var base = TANTA16_BASE;
  if (s.indexOf('__offline__/') >= 0) {
    var rest = s.split('__offline__/')[1] || '';
    var uid = rest.split('?')[0];
    var mq = rest.match(/[?&]stream=([^&]*)/); var stm = ''; if (mq) { try { stm = decodeURIComponent(mq[1]); } catch (e) { stm = mq[1]; } }
    var m3u8 = base + '/' + uid + '/live.m3u8';
    if (stm) {
      try { await Widget.http.get(base + '/demand?uid=' + encodeURIComponent(uid) + '&stream=' + encodeURIComponent(stm), { headers: {} }); } catch (e) {}
      for (var k = 0; k < 6; k++) {
        await t16_sleep(1600);
        var ok = false;
        try { var rr = await Widget.http.get(m3u8, { headers: {} }); ok = !!(rr && rr.statusCode === 200 && rr.data && String(rr.data).indexOf('#EXTM3U') >= 0); } catch (e) {}
        if (ok) return { id: 'tanta-detail', type: 'detail', mediaType: 'movie', title: 'Tanta 直播', link: m3u8, description: '已按需拉起 · 在线', overview: '地址：' + m3u8, videoUrl: m3u8, duration: 0, durationText: '' };
      }
    }
    return { id: 'tanta-off-' + uid, type: 'detail', mediaType: 'movie', title: '房间 ' + uid + ' · 已下播', link: s, description: '已尝试按需拉起但未成功（付费房/已下播/锁内无新key）', overview: '免费时段点击会即时拉起（约3-8秒）；锁内只能看已预热的池内房。', videoUrl: '', duration: 0, durationText: '' };
  }
  var url = /\.m3u8/i.test(s) ? s : (base + '/live.m3u8');
  var live = false;
  try { var r = await Widget.http.get(url, { headers: {} }); live = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0); } catch (e) {}
  return { id: 'tanta-detail', type: 'detail', mediaType: 'movie', title: 'Tanta 直播', link: url, description: live ? '在线 · HLS' : '已下播/未就绪', overview: '地址：' + url, videoUrl: live ? url : '', duration: 0, durationText: '' };
}

async function loadResource(params) {
  var link = ''; if (typeof params === 'string') link = params; else if (params) link = params.link || params.url || '';
  if (!link || String(link).indexOf('__offline__/') >= 0) return [];
  var url = /\.m3u8/i.test(String(link)) ? String(link) : (TANTA16_BASE + '/live.m3u8');
  var live = false;
  try { var r = await Widget.http.get(url, { headers: {} }); live = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0); } catch (e) {}
  if (!live) return [];
  return [{ name: '原画 HLS', description: 'm3u8', url: url }];
}
