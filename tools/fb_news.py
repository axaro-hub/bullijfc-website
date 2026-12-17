"""Fetch the latest Bulli Junior FC Facebook posts and write news.json for the home and News pages.
Runs on GitHub on a schedule. Needs the FB_PAGE_TOKEN secret (a Page access token).
If anything goes wrong it leaves news.json as it is, so the site keeps showing the last good posts."""
import json, os, sys, urllib.request, urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo

token = os.environ.get('FB_PAGE_TOKEN', '').strip()
if not token:
    print('No FB_PAGE_TOKEN set; leaving news.json unchanged.'); sys.exit(0)

q = urllib.parse.urlencode({'fields': 'message,created_time,permalink_url', 'limit': '25', 'access_token': token})
try:
    with urllib.request.urlopen('https://graph.facebook.com/me/posts?' + q, timeout=30) as r:
        data = json.load(r)
except Exception as e:
    print('Facebook request failed:', type(e).__name__); sys.exit(0)

posts = []
for p in data.get('data', []):
    msg = (p.get('message') or '').strip()
    if not msg or not p.get('permalink_url'):
        continue  # skips profile picture and cover updates, which have no text
    t = datetime.strptime(p['created_time'], '%Y-%m-%dT%H:%M:%S%z').astimezone(ZoneInfo('Australia/Sydney'))
    posts.append({'date': f'{t.day} {t:%B %Y}', 'text': msg, 'url': p['permalink_url']})
    if len(posts) == 8:
        break

if not posts:
    print('No posts with text returned; leaving news.json unchanged.'); sys.exit(0)

path = os.path.join(os.path.dirname(__file__), '..', 'news.json')
new = {'posts': posts}
try:
    old = json.load(open(path))
except Exception:
    old = None
if old == new:
    print('No change.'); sys.exit(0)
json.dump(new, open(path, 'w'), ensure_ascii=False, indent=1)
print('news.json updated with', len(posts), 'posts.')
