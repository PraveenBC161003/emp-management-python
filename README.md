# Employee Management Microservice — Python (Flask + MongoDB + Redis)

---

## Tech Stack

| Layer       | Technology                   |
|-------------|------------------------------|
| Runtime     | Python 3.9+                  |
| Framework   | Flask 3.x                    |
| Database    | MongoDB + PyMongo            |
| Cache       | Redis                        |
| Validation  | Custom (no extra deps)       |

---

## Project Structure

```
src/
├── app.py                        # Flask application factory
├── config/
│   ├── settings.py               # Env-based config
│   ├── mongo.py                  # MongoDB client + index setup
│   └── redis_client.py           # Redis client (graceful)
├── models/
│   ├── employee_model.py         # Schema builders
│   ├── group_model.py
│   └── employee_group_model.py
├── repositories/
│   ├── employee_repository.py    # All MongoDB queries
│   ├── group_repository.py
│   └── employee_group_repository.py
├── services/
│   ├── employee_service.py       # Business logic + caching + transactions
│   └── group_service.py
├── utils/
│   ├── cache_helper.py           # Redis helpers
│   └── response.py               # Standardized JSON responses
└── api/v1/
    ├── employees/
    │   ├── routes.py             # All /api/v1/employees endpoints
    │   └── validator.py          # Input validation
    └── groups/
        ├── routes.py             # All /api/v1/groups endpoints
        └── validator.py
run.py                            # Entry point
seeder.py                         # Sample data seeder
```

---

## Setup

```bash
# 1. Create virtual env
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your MongoDB URI and Redis settings

# 4. Run server
python run.py

# 5. (Optional) Seed sample data
python seeder.py
```

---

## API Reference

### Base URL: `/api/v1`

### Employees

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/employees` | List employees (paginated, filtered, sorted) |
| POST | `/employees` | Create employee |
| GET | `/employees/<id>` | Get employee with group details (`$lookup`) |
| PUT | `/employees/<id>` | Update employee |
| DELETE | `/employees/<id>` | Delete employee |
| GET | `/employees/analytics/department-count` | Department-wise count (`$group`) |
| GET | `/employees/joining-date-range?from=&to=` | Employees by joining date |
| POST | `/employees/create-and-assign-group` | Create + assign (MongoDB transaction) |
| GET | `/employees/<id>/groups` | Get employee's groups |
| POST | `/employees/<id>/groups/<gid>` | Assign to group |
| DELETE | `/employees/<id>/groups/<gid>` | Remove from group |

### Groups

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/groups` | List all groups |
| POST | `/groups` | Create group |
| GET | `/groups/<id>` | Get group |
| PUT | `/groups/<id>` | Update group |
| DELETE | `/groups/<id>` | Delete group |
| GET | `/groups/<id>/members` | Get all employees in group |

---

## Query Parameters — `GET /api/v1/employees`

| Param | Default | Description |
|-------|---------|-------------|
| page | 1 | Page number |
| limit | 10 | Items per page (max 100) |
| sortBy | createdAt | joiningDate / firstName / lastName / createdAt / department |
| sortOrder | desc | asc or desc |
| status | — | ACTIVE / INACTIVE / ON_NOTICE / TERMINATED |
| department | — | Filter by department name |

---

## Example Requests

```bash
# Create employee
curl -X POST http://localhost:5000/api/v1/employees \
  -H "Content-Type: application/json" \
  -d '{"employeeCode":"EMP010","firstName":"Arun","lastName":"Kumar","email":"arun@co.com","designation":"Intern","department":"Engineering","status":"ACTIVE","joiningDate":"2026-05-19"}'

# List with filters
curl "http://localhost:5000/api/v1/employees?page=1&limit=5&status=ACTIVE&department=Engineering&sortBy=joiningDate&sortOrder=desc"

# Department count
curl http://localhost:5000/api/v1/employees/analytics/department-count

# Joining date range
curl "http://localhost:5000/api/v1/employees/joining-date-range?from=2024-01-01&to=2024-12-31"

# Create and assign (transaction)
curl -X POST http://localhost:5000/api/v1/employees/create-and-assign-group \
  -H "Content-Type: application/json" \
  -d '{"employee":{"employeeCode":"EMP011","firstName":"Priya","lastName":"Dev","email":"priya@co.com","designation":"QA","department":"QA","status":"ACTIVE","joiningDate":"2026-05-19"},"groupId":"<objectid>"}'
```

---

## MongoDB Patterns Used

| Feature | Implementation |
|---------|---------------|
| Pagination | `.find().sort().skip().limit()` |
| Employee + groups | `$match → $lookup(employee_groups) → $lookup(groups) → $project` |
| Department count | `$group → $project → $sort` |
| Date range filter | `$gte / $lte` on `joiningDate` |
| Atomic create+assign | `client.start_session()` + `session.start_transaction()` |

---

## Redis Caching

| Event | Action |
|-------|--------|
| GET list / analytics | Cache result (default TTL 300s) |
| GET by ID | Cache individual employee |
| POST / PUT / DELETE | Invalidate all list/analytics caches |
| Group assign/remove | Invalidate employee detail + groups cache |

Redis failure is **graceful** — app continues without caching.
