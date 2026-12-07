"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = (city or "").strip() if isinstance(city, str) else ""
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience or not isinstance(experience, str):
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        company = (j.get("company") or "").strip().lower()
        title = (j.get("title") or "").strip().lower()
        city = normalize_city(j.get("city") or "").lower()
        k = (company, title, city)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city") or "")) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter deduplicated jobs by city, title substring, and fresher eligibility."""
    if not jobs:
        return []
    target_city = normalize_city(city).lower() if isinstance(city, str) and city.strip() else None
    needle = role_contains.strip().lower() if isinstance(role_contains, str) and role_contains.strip() else None

    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        norm_city = normalize_city(j.get("city") or "")
        if target_city and norm_city.lower() != target_city:
            continue
        title = j.get("title") or j.get("role") or ""
        if needle and (not isinstance(title, str) or needle not in title.lower()):
            continue
        results.append(dict(j, city=norm_city))
    return results
