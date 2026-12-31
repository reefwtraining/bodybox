#!/usr/bin/env python3
"""BODYBOX phone alerts sender. No secrets in this file.
Usage: python3 push_send.py <up|log|test> <id_token_file> [meId-or-name filter for test]
- Reads the VAPID key from Firestore data/users/coachcfg/push and subscriptions from pushSubs (coach token needed).
- up:   "Tomorrow's workout is up" to everyone (8 PM).
- log:  "Log today's scores" only to people with nothing logged today (6:30 PM, not Sunday).
- test: a test alert to subscriptions whose name contains the filter.
Each person can have several devices: pushSubs/{uid}.subs (map) plus the older single .sub field.
"""
import json, sys, datetime, urllib.request, zoneinfo
from pywebpush import webpush, WebPushException
from py_vapid import Vapid
P = 'https://firestore.googleapis.com/v1/projects/teambodybox-app/databases/(default)/documents/'
mode, tokf = sys.argv[1], sys.argv[2]
filt = (sys.argv[3] if len(sys.argv) > 3 else '').lower()
tok = open(tokf).read().strip()
def get(path):
    req = urllib.request.Request(P + path, headers={'Authorization': 'Bearer ' + tok})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
cfg = json.loads(get('data/users/coachcfg/push')['fields']['json']['stringValue'])
priv = Vapid.from_pem(cfg['vapid_private_pem'].encode())
docs, page = [], ''
while True:
    j = get('pushSubs?pageSize=300' + ('&pageToken=' + page if page else ''))
    docs += j.get('documents', []); page = j.get('nextPageToken')
    if not page: break
today = datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).date()
tds = today.isoformat()
def logged_today(uid):
    try: d = get('data/users/%s/bodybox' % uid)
    except Exception: return False
    s = d.get('fields', {}).get('json', {}).get('stringValue', '')
    if not s: return False
    A = json.loads(s); A = A.get('A', A)
    for k in ('log', 'scores', 'done', 'personal', 'skills'):
        for e in (A.get(k) or []):
            if isinstance(e, dict) and str(e.get('date', '')).startswith(tds): return True
    for v in (A.get('indr') or {}).values():
        if isinstance(v, dict) and str(v.get('date', '')).startswith(tds): return True
    return False
if mode == 'up':
    msg = {'title': 'BODYBOX', 'body': "Tomorrow's workout is up. Open the app and check your aim of the day.", 'tag': 'bb-up', 'url': './'}
elif mode == 'log':
    if today.weekday() == 6: print('Sunday: no log alert'); sys.exit(0)
    msg = {'title': 'BODYBOX', 'body': "Log today's scores. Every part, every set. That's how we see you.", 'tag': 'bb-log', 'url': './'}
else:
    msg = {'title': 'BODYBOX', 'body': 'Test alert: your BODYBOX alerts are working.', 'tag': 'bb-test', 'url': './'}
sent = failed = skipped = 0; out = []
for d in docs:
    uid = d['name'].split('/')[-1]; f = d.get('fields', {})
    name = f.get('name', {}).get('stringValue', '') or uid
    if mode == 'test' and filt not in name.lower(): continue
    if mode == 'log' and logged_today(uid): skipped += 1; continue
    subs = {}
    if f.get('sub'): 
        try: s = json.loads(f['sub']['stringValue']); subs[s['endpoint']] = s
        except Exception: pass
    for v in (f.get('subs', {}).get('mapValue', {}).get('fields', {}) or {}).values():
        try:
            s = json.loads(v['mapValue']['fields']['sub']['stringValue']); subs[s['endpoint']] = s
        except Exception: pass
    for ep, s in subs.items():
        try:
            webpush(subscription_info=s, data=json.dumps(msg), vapid_private_key=priv,
                    vapid_claims={'sub': 'mailto:teambodybox@gmail.com'}, ttl=3600)
            sent += 1; out.append(name + ' ok')
        except WebPushException as e:
            failed += 1; out.append(name + ' failed ' + str(getattr(e.response, 'status_code', '')))
print('%s: sent %d, failed %d, skipped (already logged) %d' % (mode, sent, failed, skipped))
print('; '.join(out))
