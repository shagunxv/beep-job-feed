"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit

from pyparsing import nums

CITY_ALIASES = {"bangalore": "Bengaluru","bengaluru":"Bengaluru", "gurgaon": "Gurugram","gurgram": "Gurugram", "delhi": "New Delhi", "new delhi": "New Delhi", "navi mumbai": "Mumbai", "mumbai": "Mumbai", "pune" : "Pune", "hyderabad" : "Hyderabad", "chennai": "Chennai", "kolkata": "Kolkata", "noida" : "Noida"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
   if not city:
       return ""
   cleaned = " ".join(str(city).strip().lower().split())
   if cleaned in CITY_ALIASES:
        return CITY_ALIASES[cleaned]
   return " ".join(str(city).strip().split()).title()

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    if isinstance(experience, (int,float)):
        return int(experience)
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None
 
def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(str(url).strip().lower())
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        company = " ".join(str(j.get("company", "")).strip().lower().split())
        title = " ".join(str(j.get("title", "")).strip().lower().split())
        city = normalize_city(j.get("city", "")).lower()
        url = _canonical_url(j.get("url", ""))
        key = (company, title, city, url) if url else (company, title, city)
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city = None, role_contains = None, fresher_only = True):
    """Filter cleaned jobs by city, role substring, and fresher status, newest first."""
    items = dedupe(jobs)
    if fresher_only:
        items = [j for j in items if is_fresher(j)]
    target_city = normalize_city(city).lower() if city and city.strip() else None
    needle = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    results = []
    for j in items:
        norm_city = normalize_city(j.get("city", ""))
        if target_city and norm_city.lower() != target_city:
            continue
        title = str(j.get("title", ""))
        if needle and needle not in title.lower():
            continue
        cleaned_job = dict(j, city=norm_city)
        results.append(cleaned_job)

    results.sort(key=lambda x: str(x.get("posted_on", "")), reverse = True)
    return results