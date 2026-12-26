/**
 * Tanta 预热池 · Rex 模块 v2.5
 *
 * 只读外部预热池的 /rooms.json；只显示当前在播且已预热的房间。
 * 预热池地址不写死，读 rex/tanta-pool.json（GitHub raw 固定地址）。
 */

var TANTA25_POOL_CONFIG = 'https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-pool.json';
var TANTA25_DEFAULT_BASE = '';

function t25_norm(u) {
  if (!u) return '';
  u = String(u).trim();
  if (!/^https?:\/\//i.test(u)) return '';
  return u.replace(/\/+$/, '');
}
function t25_abs(base, u) {
  if (!u) return '';
  if (/^https?:\/\//i.test(u)) return u;
  return t25_norm(base) + (u.charAt(0) === '/' ? u : '/' + u);
}
function t25_json(r) {
  if (!r || r.data === undefined || r.data === null) return null;
  if (typeof r.data === 'object') return r.data;
  try { return JSON.parse(String(r.data)); } catch (e) { return null; }
}
async function t25_config() {
  try {
    var r = await Widget.http.get(TANTA25_POOL_CONFIG, { headers: {} });
    if (r && r.statusCode === 200) {
      var j = t25_json(r);
      if (j && t25_norm(j.pool)) return { base: t25_norm(j.pool), note: j.note || '' };
    }
  } catch (e) {}
  try {
    var s = Widget.storage.get('tanta25_pool');
    if (s) {
      var o = JSON.parse(s);
      if (o && t25_norm(o.pool)) return { base: t25_norm(o.pool), note: o.note || '' };
    }
  } catch (e) {}
  return { base: t25_norm(TANTA25_DEFAULT_BASE), note: '' };
}
function t25_hint(reason) {
  return { id: 'tanta25-hint', type: 'detail', mediaType: 'movie', title: 'Tanta 预热池', link: '', description: String(reason || ''), overview: String(reason || '') };
}

async function loadList(params) {
  var p = params || {};
  var cfg = await t25_config();
  var base = t25_norm(p.base) || cfg.base;
  if (!base) {
    return [t25_hint('预热池地址未配置：请在 rex/tanta-pool.json 填写 pool 地址')];
  }
  var rooms = [];
  try {
    var r = await Widget.http.get(base + '/rooms.json', { headers: {} });
    var j = t25_json(r);
    rooms = Array.isArray(j) ? j : ((j && j.rooms) || []);
  } catch (e) {
    return [t25_hint('预热池连接失败：' + base)];
  }
  var items = [];
  for (var i = 0; i < rooms.length; i++) {
    var x = rooms[i] || {};
    var slot = String(x.slot || x.uid || x.id || '');
    if (!slot) continue;
    // 只显示在播；服务端 rooms.json 以 30 秒切片为准，显式 live=false 也跳过
    if (x.live === false || x.online === false) continue;
    if (!x.url) continue;
    var url = t25_abs(base, x.url);
    var name = x.title || x.nickname || ('房间 ' + slot);
    var nums = x.nums ? (' · ' + x.nums + '人') : '';
    items.push({
      id: 'tanta25-' + slot,
      type: 'detail',
      mediaType: 'movie',
      title: name + ' · 预热中' + nums,
      link: url,
      description: '预热池 · 在线' + nums + (x.type == 2 ? ' · 付费房' : ''),
    });
  }
  if (!items.length) return [t25_hint('预热池暂无在播主播')];
  return items;
}

async function loadDetail(link) {
  var url = String(link || '');
  if (!/^https?:\/\//i.test(url)) return t25_hint('无效的预热地址');
  var ok = false;
  try {
    var r = await Widget.http.get(url, { headers: {} });
    ok = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0);
  } catch (e) {}
  return {
    id: 'tanta25-detail', type: 'detail', mediaType: 'movie',
    title: 'Tanta 预热池', link: url,
    description: ok ? '在线 · HLS' : '未就绪/已下播',
    overview: url,
    videoUrl: ok ? url : '',
    duration: 0, durationText: ''
  };
}

async function loadResource(params) {
  var link = '';
  if (typeof params === 'string') link = params;
  else if (params) link = params.link || params.url || '';
  if (!/^https?:\/\//i.test(String(link))) return [];
  var url = String(link);
  var ok = false;
  try {
    var r = await Widget.http.get(url, { headers: {} });
    ok = !!(r && r.statusCode === 200 && r.data && String(r.data).indexOf('#EXTM3U') >= 0);
  } catch (e) {}
  if (!ok) return [{ name: '❌ 预热流未就绪', description: '主播已下播或中继未起播', url: url }];
  return [{ name: 'HLS', description: '预热池在线', url: url }];
}

WidgetMetadata = {
  id: 'user.tanta25',
  title: 'Tanta 预热池',
  description: '探他 · 外部预热池（只显示在播房间）',
  author: 'tanta',
  version: '2.5.0',
  requiredVersion: '0.0.1',
  detailCacheDuration: 15,
  site: '',
  iconurl: '',
  modules: [
    {
      id: 'tanta25-pool',
      title: '预热池',
      description: '只显示外部预热池中仍在出片的房间',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadList',
      params: [
        { name: 'base', title: '预热池地址（留空读配置）', type: 'input', value: '' },
      ],
    },
    {
      id: 'tanta25-resource',
      title: '播放资源',
      description: '预热池 HLS',
      requiresWebView: false,
      cacheDuration: 0,
      functionName: 'loadResource',
      type: 'stream',
      params: [
        { name: 'link', title: '播放链接', type: 'input', value: '' },
      ],
    },
  ],
};
