import copy
from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import load, search

client = TestClient(app)

SAMPLE_JOBS = [
    {
        "id": "J1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://jobs.example.com/1",
    },
    {
        "id": "J2",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-20",
        "url": "https://jobs.example.com/2",
    },
    {
        "id": "J3",
        "title": "Senior Backend Developer",
        "company": "Orbit Retail",
        "city": "Mumbai",
        "experience": "3-5 years",
        "posted_on": "2026-11-25",
        "url": "https://jobs.example.com/3",
    },
    {
        "id": "J4",
        "title": "Backend Developer",
        "company": "Kite Finance",
        "city": "Navi Mumbai",
        "experience": "1-3 years",
        "posted_on": "2026-11-15",
        "url": "https://jobs.example.com/4",
    },
]


def test_search_city_filtering_and_aliases():
    res = search(SAMPLE_JOBS, city="Bengaluru")
    assert [j["id"] for j in res] == ["J2"]
    assert res[0]["city"] == "Bengaluru"

    res_alias = search(SAMPLE_JOBS, city="bangalore")
    assert [j["id"] for j in res_alias] == ["J2"]


def test_search_role_filtering_case_insensitive():
    res = search(SAMPLE_JOBS, role_contains="ANALYST")
    assert [j["id"] for j in res] == ["J1"]


def test_search_combined_city_and_role():
    res = search(SAMPLE_JOBS, city="pune", role_contains="data")
    assert [j["id"] for j in res] == ["J1"]


def test_search_fresher_only_and_disabled():
    fresher_res = search(SAMPLE_JOBS)
    assert [j["id"] for j in fresher_res] == ["J1", "J2", "J4"]

    all_res = search(SAMPLE_JOBS, fresher_only=False)
    assert [j["id"] for j in all_res] == ["J1", "J2", "J3", "J4"]


def test_search_empty_and_missing_optional_params():
    assert len(search(SAMPLE_JOBS, city="   ", role_contains="")) == 3
    assert search(SAMPLE_JOBS, city="Chennai") == []
    assert search([]) == []


def test_search_handles_missing_or_malformed_fields():
    dirty = [
        {"title": None, "company": "X", "city": None, "experience": "Fresher"},
        {"company": "Y", "city": "Pune", "experience": None},
        {"title": "QA Intern", "company": "Z", "city": "Pune", "experience": "Internship"},
    ]
    res = search(dirty, city="pune", role_contains="qa")
    assert len(res) == 1
    assert res[0]["title"] == "QA Intern"


def test_search_does_not_mutate_original_jobs():
    original = copy.deepcopy(SAMPLE_JOBS)
    res = search(original, fresher_only=False)
    res[0]["title"] = "Modified"
    assert original == SAMPLE_JOBS


def test_api_get_jobs_default_and_sorted_newest_first():
    resp = client.get("/jobs")
    assert resp.status_code == 200
    body = resp.json()
    assert "count" in body and "jobs" in body
    assert body["count"] == len(body["jobs"]) > 0
    dates = [j["posted_on"] for j in body["jobs"]]
    assert dates == sorted(dates, reverse=True)


def test_api_get_jobs_filters_and_preserves_fields():
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == len(body["jobs"]) > 0
    expected_keys = {"id", "title", "company", "city", "experience", "posted_on", "url"}
    for job in body["jobs"]:
        assert expected_keys.issubset(job.keys())
        assert job["city"] == "Pune"
        assert "analyst" in job["title"].lower()


def test_api_get_jobs_fresher_only_false_returns_more_jobs():
    fresher_count = client.get("/jobs").json()["count"]
    all_count = client.get("/jobs", params={"fresher_only": "false"}).json()["count"]
    assert all_count > fresher_count


def test_api_get_jobs_empty_results_and_empty_query():
    empty_city = client.get("/jobs", params={"city": "NoSuchCity"})
    assert empty_city.status_code == 200
    assert empty_city.json() == {"count": 0, "jobs": []}

    empty_q = client.get("/jobs", params={"q": ""})
    assert empty_q.status_code == 200
    assert empty_q.json()["count"] == client.get("/jobs").json()["count"]


def test_api_get_jobs_invalid_fresher_only_param():
    resp = client.get("/jobs", params={"fresher_only": "notabool"})
    assert resp.status_code == 422
