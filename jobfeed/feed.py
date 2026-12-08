"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"fbclid", "gclid", "ref"}  # plus anything starting with utm_
DEFAULT_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _squash(text):
    """Trim and collapse inner spaces: '  navi   mumbai ' -> 'navi mumbai'."""
    return " ".join((text or "").split())

def normalize_city(city):
    c = _squash(city)
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def _is_tracking(param):
    p = param.lower()
    return p.startswith("utm_") or p in TRACKING_PARAMS

def clean_url(url):
    """Lower-case scheme/host, drop tracking params (utm_*, fbclid...) and a trailing slash."""
    parts = urlsplit((url or "").strip())
    query = [(k, v) for k, v in parse_qsl(parts.query) if not _is_tracking(k)]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))

def _dedupe_key(job):
    """Same company + title + city (ignoring case, spacing and city aliases) AND the same URL
    once tracking params are dropped. Without a URL this is just company + title + city."""
    return (_squash(job.get("company")).lower(), _squash(job.get("title")).lower(),
            normalize_city(job.get("city")), clean_url(job.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + URL, see _dedupe_key)."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _with_clean_city(job):
    return dict(job, city=normalize_city(job.get("city")))

def fresher_feed(jobs):
    return [_with_clean_city(j) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean feed filtered by city (aliases and case ignored) and a case-insensitive
    substring of the title, sorted newest first. None or "" means "don't filter"."""
    feed = fresher_feed(jobs) if fresher_only else [_with_clean_city(j) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        feed = [j for j in feed if j["city"] == want]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        feed = [j for j in feed if q in (j.get("title") or "").lower()]
    return sorted(feed, key=lambda j: j.get("posted_on") or "", reverse=True)
