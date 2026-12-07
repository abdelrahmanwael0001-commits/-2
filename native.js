/* Phone alarm layer: schedules a real Android notification (with alarm sound) at the start of every study session,
   so it rings even when the app is closed. Does nothing in a normal browser. */
(function () {
  var P = window.__planner;
  var C = window.Capacitor;
  if (!P || !C || !C.isNativePlatform || !C.isNativePlatform()) return;
  var LN = C.Plugins && C.Plugins.LocalNotifications;
  if (!LN) return;

  var st = 'checking'; // checking | ask | on | denied | fail
  var note = '';
  var timer = null;
  var DAYS_AHEAD = 21;

  function refresh() { P.refreshUI(); }

  P.nativeUI = function (btn, lbl, noteEl) {
    btn.setAttribute('aria-pressed', st === 'on' ? 'true' : 'false');
    var l = { on: 'منبه الموبايل شغّال', ask: 'فعّل التنبيهات', denied: 'فعّل التنبيهات', checking: 'ثانية واحدة...', fail: 'المنبه مش متاح' };
    var n = {
      on: 'المنبه بيرن في ميعاد كل حصة حتى لو التطبيق مقفول. دوس على الزرار عشان تجرّب النغمة بعد 5 ثواني.',
      ask: 'عشان المنبه يرن لازم تسمح بالتنبيهات. دوس على الزرار.',
      denied: 'التنبيهات مقفولة. افتح إعدادات الموبايل، ثم التطبيقات، ثم منظم المذاكرة، ثم الإشعارات وشغّلها.',
      checking: 'بجهّز المنبه...',
      fail: 'المنبه مش شغّال على الجهاز ده.'
    };
    lbl.textContent = l[st];
    noteEl.textContent = n[st] + (note ? ' ' + note : '');
  };

  function schedule() {
    if (st !== 'on') return;
    var state = P.getState();
    var now = new Date();
    var today = P.midnight(now);
    LN.getPending().then(function (r) {
      var old = (r && r.notifications) || [];
      if (!old.length) return;
      return LN.cancel({ notifications: old.map(function (n) { return { id: n.id }; }) });
    }).then(function () {
      var list = [], id = 1;
      for (var off = 0; off < DAYS_AHEAD; off++) {
        var d = P.addDays(today, off);
        P.planFor(d).blocks.forEach(function (b) {
          if (state.done[b.key]) return;
          var at = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 0, b.from, 0);
          if (at <= now) return;
          list.push({
            id: id++,
            title: 'وقت مذاكرة ' + b.s.name,
            body: P.fmt(b.from) + ' – ' + P.fmt(b.to) + ' · ' + P.dur(b.min),
            schedule: { at: at, allowWhileIdle: true },
            channelId: 'study'
          });
        });
      }
      if (list.length) return LN.schedule({ notifications: list });
    }).catch(function () {
      note = 'ماقدرتش أجهّز كل المنبهات. افتح التطبيق تاني.';
      refresh();
    });
  }

  P.onChange = function () {
    clearTimeout(timer);
    timer = setTimeout(schedule, 500);
  };

  function exactCheck() {
    if (!LN.checkExactNotificationSetting) return Promise.resolve();
    return LN.checkExactNotificationSetting().then(function (r) {
      if (r && r.exact_alarm === 'denied') {
        note = 'عشان المنبه يرن في ميعاده بالظبط، افتح إعدادات التطبيق وفعّل "المنبهات والتذكيرات".';
      }
    }).catch(function () {});
  }

  function enable() {
    return LN.createChannel({
      id: 'study',
      name: 'مواعيد المذاكرة',
      description: 'منبه بداية كل حصة مذاكرة',
      importance: 5,
      visibility: 1,
      sound: 'alarm.wav',
      vibration: true,
      lights: true
    }).then(function () {
      st = 'on';
      schedule();
      return exactCheck();
    });
  }

  function testRing() {
    note = 'هيرن بعد 5 ثواني. تقدر تقفل الشاشة عشان تجرّب.';
    refresh();
    LN.schedule({
      notifications: [{
        id: 999999,
        title: 'تجربة المنبه',
        body: 'لو سمعت النغمة يبقى المنبه شغّال.',
        schedule: { at: new Date(Date.now() + 5000), allowWhileIdle: true },
        channelId: 'study'
      }]
    }).catch(function () { note = 'التجربة ماشتغلتش.'; refresh(); });
    setTimeout(function () { note = ''; refresh(); }, 9000);
  }

  P.nativeClick = function () {
    if (st === 'on') { testRing(); return; }
    if (st === 'ask' || st === 'denied') {
      LN.requestPermissions().then(function (r) {
        if (r && r.display === 'granted') return enable();
        st = 'denied';
      }).catch(function () { st = 'fail'; }).then(refresh);
    }
  };

  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible' && st === 'on') schedule();
  });

  LN.checkPermissions().then(function (r) {
    if (r && r.display === 'granted') return enable();
    st = (r && r.display === 'denied') ? 'denied' : 'ask';
  }).catch(function () { st = 'fail'; }).then(refresh);
})();
