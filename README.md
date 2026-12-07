# job-feed-starter

A Python job feed and search API that cleans `data/jobs.json` (325 fictional job posts) into a deduplicated, normalized feed with fresher-friendly filtering.

## Requirements

- Python 3.10+ (tested on Python 3.14.5)
- Dependencies: `fastapi`, `uvicorn`, `pytest`, `httpx` (see `requirements.txt`)

## Installation

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
pytest -q
```

## Running the API

Start the FastAPI server with Uvicorn:

```bash
uvicorn jobfeed.api:app --reload
```

## API Endpoint

### `GET /jobs`

Returns matching jobs sorted newest first (`posted_on` descending).

#### Query Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `city` | string | `null` | Filter jobs by city (case-insensitive, supports aliases like `Bangalore` -> `Bengaluru`) |
| `q` | string | `null` | Case-insensitive substring match on job title/role |
| `fresher_only` | boolean | `true` | When `true`, returns only fresher-eligible jobs (0 or 1 minimum years) |

#### Example Requests

```http
GET /jobs
GET /jobs?city=Pune
GET /jobs?q=analyst
GET /jobs?city=Pune&q=analyst
GET /jobs?fresher_only=false
GET /jobs?city=Mumbai&q=developer&fresher_only=true
```

#### Example Response

```json
{
  "count": 1,
  "jobs": [
    {
      "id": "J118",
      "title": "Data Analyst",
      "company": "Acme Labs",
      "city": "Pune",
      "experience": "0-2 yrs",
      "posted_on": "2026-11-28",
      "url": "https://jobs.example.com/118"
    }
  ]
}
```
# beep-engineering-backend-search-api
