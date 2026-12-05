# Session 05 demo kit: 12 GitHub + Copilot features in 4 live demos

A small fictional Flask "orders API" with sample data only 

| Folder / file | What it is |
|---|---|
| `baseline/` | Clean `main` branch. `requests==2.31.0` is pinned on purpose so Dependabot raises an alert. `config/settings.prod.yaml` is a sample file for the content exclusion demo. |
| `pr-changes/` | The feature branch `feature/order-search-export`, with 7 planted issues. |
| `solution/` | Fixed `app.py` / `orders.py` and `tests/test_security.py` (7 security tests that fail on the PR branch and pass after the fixes). |
| `setup.sh` / `setup.ps1` | Push `main` to a new repo; optionally push the seeded PR branch (backup repo). |
| `stage-pr-changes.sh` / `.ps1` | Copy the feature code into your live repo as uncommitted changes (Demo 1). |

## Four demos, twelve features
| Demo | Features |
|---|---|
| 1. From local change to protected merge | Copilot code review, PR summaries, review comments, automatic vs manual review, rulesets with required approvals |
| 2. Code scanning + Copilot Autofix | CodeQL code scanning, Copilot Autofix |
| 3. Dependabot alert to safe update | Dependabot alerts, Dependabot security updates |
| 4. Secrets and sensitive files | Push protection, secret scanning, Copilot content exclusion |

## Set up (the day before)
1. Create two new **public**, empty repos on the account that has your Copilot licence: one live, one backup.
2. Run `./setup.sh <repo-url>` (or `.\setup.ps1 <repo-url>`). Answer **n** for the live repo and **y** for the backup repo.
3. In both repos: Settings > Advanced Security: Dependency graph, Dependabot alerts, Dependabot security updates, Secret Protection, Push protection, and CodeQL analysis > Default. Settings > Rules > Rulesets: require a pull request with 1 approval on `main`.
4. Add your co-presenter as a collaborator (write access) so they can approve PRs.
5. Content exclusion needs an **organisation-owned** repo with Copilot Business or Enterprise: push the kit there and add `/config/**` under the repo's Settings > Copilot > Content exclusion.
6. One hour before: create a throwaway fine-grained personal access token (1-day expiry, read-only, no permissions) for the push protection demo. Revoke it right after.

## Planted issues
| # | Issue | Where | Expected from |
|---|---|---|---|
| 1 | SQL injection in order search | `orders.py` `search_orders` | CodeQL + Copilot |
| 2 | Missing owner check on invoice | `app.py` `/orders/<id>/invoice` | Copilot review |
| 3 | Hard-coded API key (custom format, so secret scanning won't catch it) | `app.py` `EXPORT_API_KEY` | Copilot review |
| 4 | Unsafe YAML loading | `app.py` `/orders/import` | CodeQL + Copilot |
| 5 | Customer email in logs | `app.py` `/orders/export` | Copilot review |
| 6 | Debug mode left on | `app.py` `app.run(debug=True)` | CodeQL |
| 7 | Import skips validation | `orders.py` `bulk_import` | Copilot review |

AI review is non-deterministic: Copilot may miss some or flag extras. That's the triage lesson.

## Run locally (VS Code)
```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: . .venv/bin/activate
pip install -r requirements.txt
pytest -q
```
Copy `solution/tests/test_security.py` into `tests/` on the PR branch and run `pytest -q`: the security tests fail until the findings are fixed.
# orders-api-backup
