#!/usr/bin/env python3
"""External probe for the CockatooMind public status page (runs on GitHub Actions, outside the home network).
Writes out/status.json (latest) and out/history.json (compact rows, 30 days). Only public, non-sensitive fields."""
import json, os, sys, time, urllib.request, urllib.error
URL = 'https://cockatoomind.com/wp-json/sydtech/v1/status'
HOME = 'https://cockatoomind.com/'
UA = 'cockatoomind-status-probe/1.0 (+https://github.com/z1xcvb12/cockatoomind-status)'
def get(u):
    t0 = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Cache-Control': 'no-cache'}), timeout=25)
        return r.status, r.read(200000), int((time.time()-t0)*1000)
    except urllib.error.HTTPError as e: return e.code, b'', int((time.time()-t0)*1000)
    except Exception: return 0, b'', int((time.time()-t0)*1000)
now = int(time.time())
code, body, ms = get(URL)
try: j = json.loads(body) if code == 200 else {}
except Exception: j = {}
hcode, _, hms = get(HOME)
api_ok = code == 200 and j.get('ok') is True
db_ok = bool(j.get('db')); cron_ok = bool((j.get('cron') or {}).get('ok', j.get('cron_ok', False)))
maint = bool(j.get('maintenance'))
if maint: state = 'maintenance'
elif api_ok and db_ok and hcode == 200: state = 'up'
elif hcode == 200 or code == 200: state = 'degraded'
else: state = 'down'
cur = {'t': now, 'state': state, 'http': code, 'home_http': hcode, 'ms': ms, 'home_ms': hms,
       'db': db_ok, 'jobs': cron_ok, 'version': j.get('version') if isinstance(j.get('version'), str) else None}
os.makedirs('out', exist_ok=True)
hist = []
try: hist = json.load(open('prev/history.json'))
except Exception: pass
hist = [h for h in hist if isinstance(h, list) and h and h[0] > now - 30*86400]
hist.append([now, {'up': 1, 'degraded': 2, 'down': 0, 'maintenance': 3}[state], ms])
json.dump(hist, open('out/history.json', 'w'), separators=(',', ':'))
json.dump(cur, open('out/status.json', 'w'), indent=1)
print(json.dumps(cur))
