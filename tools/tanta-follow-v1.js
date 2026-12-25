// tanta-follow-v1.js — 付费时段不点直播间，直接关注 + 拉关注列表
// 用法：frida -U -p <探他PID> -l tanta-follow-v1.js
// 命令：
//   follow("<主播uid>","<roomid>")      // 关注/取关切换；先确认未关注
//   getFollow(1)                        // 拉关注列表第 1 页，打印原始 JSON
//   getRecommendLive(1)                 // 拉推荐列表
//   getClassLiveNew(1,1)                // 分类 1 第 1 页
//   getFilterLive("<主播uid>")           // 单个主播的直播状态
// 说明：依赖 App 自己的 HttpClient，不走 Live.checkLive，不会弹 40018

'use strict';

if (!Java.available) {
  console.log('[fatal] Java 不可用');
} else {
  Java.perform(function () {
    var HttpClient = Java.use('com.yunbao.common.http.HttpClient');
    var j30 = Java.use('defpackage.j30');
    var HttpCallback = Java.use('com.yunbao.common.http.HttpCallback');

    function makeCb(tag) {
      return Java.registerClass({
        name: 'com.tanta.ProbeCb' + Math.floor(Math.random() * 1e9),
        superClass: HttpCallback,
        methods: {
          onSuccess: function (code, msg, info) {
            var text = (info && info.length) ? String(info[0]) : '';
            console.log('[' + tag + '] code=' + code + ' msg=' + msg + ' len=' + text.length);
            if (text) console.log('[' + tag + '-JSON] ' + text.substring(0, 4000));
          },
          onError: function () {
            console.log('[' + tag + '] onError');
          }
        }
      });
    }

    function main(fn) {
      try { Java.scheduleOnMainThread(fn); } catch (e) { fn(); }
    }

    function ownUid() { return String(j30.q().C()); }
    function ownToken() { return String(j30.q().B()); }

    globalThis.follow = function (touid, roomid) {
      var cb = makeCb('setAttent').$new();
      main(function () {
        try {
          HttpClient.getInstance().get('User.setAttent', 'setAttention')
            .params('uid', ownUid())
            .params('token', ownToken())
            .params('roomid', String(roomid || ''))
            .params('touid', String(touid))
            .execute(cb);
          console.log('[follow] sent touid=' + touid + ' roomid=' + (roomid || ''));
        } catch (e) { console.log('[follow] err ' + e); }
      });
    };

    function homeGet(service, tag, pairs) {
      var cb = makeCb(tag).$new();
      main(function () {
        try {
          var req = HttpClient.getInstance().get(service, tag);
          req.params('uid', ownUid()).params('token', ownToken());
          for (var i = 0; i < pairs.length; i++) req.params(pairs[i][0], pairs[i][1]);
          req.execute(cb);
          console.log('[' + tag + '] sent ' + service);
        } catch (e) { console.log('[' + tag + '] err ' + e); }
      });
    }

    globalThis.getFollow = function (page) {
      homeGet('Home.getFollow', 'getFollow', [['live_type', 0], ['p', page || 1]]);
    };
    globalThis.getRecommendLive = function (page) {
      homeGet('Home.getRecommendLive', 'getRecommendLive', [['p', page || 1]]);
    };
    globalThis.getClassLiveNew = function (classid, page) {
      homeGet('Home.getClassLiveNew', 'getClassLiveNew', [['liveclassid', classid || 1], ['p', page || 1]]);
    };
    globalThis.getFilterLive = function (liveUid) {
      homeGet('Home.getFilterLive', 'getFilterLive', [['live_uid', String(liveUid)]]);
    };

    console.log('[info] tanta-follow-v1 loaded; commands: follow(uid,roomid), getFollow(p), getRecommendLive(p), getClassLiveNew(classid,p), getFilterLive(uid)');
  });
}
