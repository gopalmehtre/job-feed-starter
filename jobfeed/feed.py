"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"fbclid", "gclid", "ref"}  # plus anything starting with utm_
DEFAULT_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = (city or "").strip()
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
    if job.get("url"):
        return clean_url(job["url"])
    return (job["company"].strip().lower(), job["title"].strip().lower(), normalize_city(job["city"]))

def dedupe(jobs):
    """Remove the same post listed twice: same URL once tracking params are dropped.
    Posts without a URL fall back to company + title + city, ignoring case."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]
