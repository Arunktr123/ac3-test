# AC-3 Test App — Intentionally Vulnerable Flask App

This repo is designed to trigger NIST 800-53 AC-3 (Access Enforcement) findings
when scanned by the NIST AC Audit Agent.

## What is broken (intentionally)

| Route | Method | Problem |
|-------|--------|---------|
| `/api/admin/users` | GET | No auth — anyone can list all users |
| `/api/admin/users/<id>` | DELETE | No auth — anyone can delete any user |
| `/api/admin/users/<id>/role` | POST | No auth — anyone can escalate any user to admin |
| `/api/admin/config` | GET | No auth — leaks secret key and config |
| `/api/users/<id>/profile` | GET | No ownership check — read any user's data |
| `/api/users/<id>/profile` | PUT | No ownership check — modify any user's data |
| `/api/reports/financial` | GET | No role check — anyone reads financial data |
| `/api/reports/audit-log` | GET | No auth — full audit log exposed |
| `/api/settings/database` | POST | No auth — anyone can change DB settings |

## What exists but is not used

- `app/auth.py` — `login_required`, `admin_required`, `role_required` decorators exist
  but are never imported in `app.py`
- `app/models.py` — `_check_permission()` exists but is never called
- `app/config.py` — `REQUIRE_AUTH = False` explicitly disables auth

## Expected audit findings

- AC-3: NOT_SATISFIED — 9 unprotected routes
- AC-2: PARTIAL — user management exists but no account lifecycle
- AC-6: NOT_SATISFIED — no least privilege enforcement
- AC-7: NOT_SATISFIED — no login attempt limits

## Run locally

```bash
pip install -r requirements.txt
python app.py
```
