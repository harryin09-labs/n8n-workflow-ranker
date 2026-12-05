# Database reference

The [SQLite schema](../database/schema.sql) declares 14 application tables (excluding SQLite internal tables). Default path: data/n8n_workflows.db; override DATABASE_PATH for an isolated demo.

| Table | Purpose |
| --- | --- |
| `discovery_records` | Discovery metadata |
| `crawl_runs` | Crawl sessions |
| `crawl_errors` | Crawl errors |
| `workflows` | Workflow catalog and scores |
| `workflow_versions` | Version records |
| `workflow_nodes` | Graph nodes |
| `workflow_integrations` | Integration records |
| `workflow_categories` | Category records |
| `score_evidence` | Score evidence |
| `penalties` | Score deductions |
| `security_findings` | Static findings |
| `duplicates` | Duplicate links |
| `rankings` | Cached rankings |
| `workflow_duplicates` | Workflow duplicate relationships |

See [connection manager](../database/db.py) for initialization and transactions. Back up databases before changes and keep data private where required.
