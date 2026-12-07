# Notes

- **What broke:** `normalize_city` matched `CITY_ALIASES` case-sensitively (`"Bangalore"` missed `"bangalore"`). `min_years` returned `nums[-1]` instead of `min(...)`, misclassifying `"0-2 yrs"` and `"1-3 years"` as non-fresher. `dedupe` compared raw `(company, title, city)` case-sensitively without normalizing city.
- **What changed:** Fixed `normalize_city` to lowercase keys before alias lookup, updated `min_years` to return the smallest extracted integer, and updated `dedupe` to compare lowercased company, title, and normalized city (ignoring URL tracking params).
- **Added:** Implemented `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`, a FastAPI `GET /jobs` endpoint in `jobfeed/api.py` (sorted newest first), `requirements.txt`, `.gitignore`, and unit/API tests in `tests/test_search_and_api.py`.
- **Not implemented:** Left out the optional Frontend track (mobile-first static page and deployment) to focus strictly on the Backend Search API track, and did not add a database or caching layer since `data/jobs.json` is 325 records.
