/* BODYBOX phone alerts. No secrets in this file: the alert key is read from Firestore (data/users/coachcfg/push).
   - New app message (one-on-one): alerts the person it was sent to. Athlete -> coach messages alert Reef.
   - Team chat: alerts Reef.
   - 6:30 PM ET (not Sunday): "Log today's scores" to people with nothing logged today.
   - 8:00 PM ET: "Tomorrow's workout is up" to everyone. */
const { onDocumentCreated } = require('firebase-functions/v2/firestore');
const { onSchedule } = require('firebase-functions/v2/scheduler');
const { setGlobalOptions, logger } = require('firebase-functions/v2');
const admin = require('firebase-admin');
const webpush = require('web-push');
const crypto = require('crypto');

setGlobalOptions({ region: 'us-central1', maxInstances: 3 });
admin.initializeApp();
const db = admin.firestore();
const REEF = '9AEWePdhylZ92J8rgI3HZx7oK3G2';

let ready = null;
function setup() {
  if (!ready) ready = (async () => {
    const s = await db.doc('data/users/coachcfg/push').get();
    const c = JSON.parse(s.get('json'));
    const d = crypto.createPrivateKey(c.vapid_private_pem).export({ format: 'jwk' }).d;
    webpush.setVapidDetails('mailto:teambodybox@gmail.com', c.vapid_public, d);
  })();
  return ready;
}

function subsOf(snap) {
  const f = snap.data() || {}, out = {};
  const add = js => { try { const s = JSON.parse(js); if (s && s.endpoint) out[s.endpoint] = s; } catch (e) {} };
  if (f.sub) add(f.sub);
  Object.values(f.subs || {}).forEach(v => v && v.sub && add(v.sub));
  return Object.values(out);
}

async function pushTo(uid, msg) {
  await setup();
  const snap = await db.doc('pushSubs/' + uid).get();
  if (!snap.exists) return 0;
  let n = 0;
  for (const s of subsOf(snap)) {
    try { await webpush.sendNotification(s, JSON.stringify(msg), { TTL: 3600 }); n++; }
    catch (e) { logger.warn('push failed', uid, e.statusCode || e.message); }
  }
  return n;
}

const short = t => { t = String(t || '').replace(/\s+/g, ' ').trim(); return t.length > 90 ? t.slice(0, 87) + '...' : t; };

exports.dmAlert = onDocumentCreated('dms/{uid}/msgs/{mid}', async ev => {
  const m = ev.data && ev.data.data(); if (!m) return;
  const to = ev.params.uid, from = m.uid;
  if (from && from !== to) {
    await pushTo(to, { title: 'New message from ' + (from === REEF ? 'Coach Reef' : (m.name || 'Team BodyBox')), body: short(m.text), tag: 'bb-dm', url: './' });
  } else if (to !== REEF) {
    await pushTo(REEF, { title: 'Message from ' + (m.name || 'an athlete'), body: short(m.text), tag: 'bb-dm-' + to, url: './' });
  }
});

exports.teamChatAlert = onDocumentCreated('chat/{mid}', async ev => {
  const m = ev.data && ev.data.data(); if (!m || m.uid === REEF) return;
  await pushTo(REEF, { title: 'Team chat: ' + (m.name || 'someone'), body: short(m.text), tag: 'bb-team', url: './' });
});

function etToday() {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
}
async function loggedToday(uid, day) {
  try {
    const s = await db.doc('data/users/' + uid + '/bodybox').get(); if (!s.exists) return false;
    let A = JSON.parse(s.get('json') || '{}'); A = A.A || A;
    const hit = e => e && typeof e === 'object' && String(e.date || '').startsWith(day);
    for (const k of ['log', 'scores', 'done', 'personal', 'skills']) if ((A[k] || []).some(hit)) return true;
    return Object.values(A.indr || {}).some(hit);
  } catch (e) { return false; }
}

exports.logScoresAlert = onSchedule({ schedule: '30 18 * * 1-6', timeZone: 'America/New_York' }, async () => {
  const day = etToday(); const all = await db.collection('pushSubs').get(); let n = 0;
  for (const d of all.docs) {
    if (await loggedToday(d.id, day)) continue;
    n += await pushTo(d.id, { title: 'BODYBOX', body: "Log today's scores. Every part, every set. That's how we see you.", tag: 'bb-log', url: './' });
  }
  logger.info('log alerts sent', n);
});

exports.workoutUpAlert = onSchedule({ schedule: '0 20 * * *', timeZone: 'America/New_York' }, async () => {
  const all = await db.collection('pushSubs').get(); let n = 0;
  for (const d of all.docs) n += await pushTo(d.id, { title: 'BODYBOX', body: "Tomorrow's workout is up. Open the app and check your aim of the day.", tag: 'bb-up', url: './' });
  logger.info('workout-up alerts sent', n);
});
