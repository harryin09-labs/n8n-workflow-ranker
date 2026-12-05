# Internal REST API

Source: [api/app.py](../api/app.py). Start with the intended DATABASE_PATH and the [local server command](INSTALLATION.md#dashboard-and-api). Interactive OpenAPI documentation is at http://127.0.0.1:8000/docs.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/stats` | Summary metrics |
| GET | `/workflows` | Filter and paginate records |
| GET | `/workflows/{workflow_id}` | Workflow evidence and details |
| GET | `/rankings` | List ranking names |
| GET | `/rankings/daily-life` | Daily-life rankings |
| GET | `/rankings/{list_name}` | Named leaderboard |
| GET | `/categories` | Categories |
| GET | `/integrations` | Integrations |
| GET | `/search` | Keyword search |
| GET | `/recommend` | Natural-language recommendation query |
| GET | `/duplicates` | Duplicate links |

Examples: `/workflows?page=1&limit=20`, `/search?q=library`, `/recommend?q=telegram`. These are internal endpoints; do not expose without appropriate authentication and authorization. See OpenAPI for exact parameters and response models.
