# Vehicle Maintenance Tracker

Vehicle Maintenance Tracker is a private digital garage built with Django. It keeps vehicle details, mileage, service
history, maintenance schedules and document expirations in one place.

**[Live demo on Railway](https://vehicle-tracker.up.railway.app/)**

Developed as the final project for SoftUni's Django Advanced course. Register a regular account to try the Free plan.
VIP access is granted by an administrator; the application does not process payments.

## Features

- User registration, authentication and personal dashboard.
- Add vehicles manually when no catalog data is available, or select a manufacturer, model, generation and engine from
  the catalog.
- Store an optional registration number and VIN. Each populated value must be unique within the owner's garage, ignoring
  letter case.
- Odometer history with chronological mileage validation.
- Service records, maintenance costs and categorized maintenance checklists.
- Date- and mileage-based maintenance schedules.
- Vehicle document metadata, expiration dates and in-app reminders.
- Free and VIP subscription groups with resource limits and permissions.
- Read-only REST API for VIP users and superusers, restricted to vehicles they own.
- Customized Django administration using Unfold.
- Responsive Tailwind CSS interface and custom HTTP 400, 403, 404 and 500 pages.

## Technology stack

The development environment used the following versions:

| Technology            | Version    |
|-----------------------|------------|
| Python                | 3.15.2     |
| Django                | 6.1.4      |
| Django REST Framework | 3.18.3     |
| PostgreSQL            | 16         |
| psycopg               | 3.3.9      |
| Celery                | 5.7.0      |
| Redis server          | 7 (Alpine) |
| Django Unfold         | 0.111.0    |
| Tailwind CSS          | 4.3.5      |
| Node.js               | 24.18.0    |
| npm                   | 11.16.0    |

Python packages are pinned in `requirements.txt`; the frontend dependency lockfile is `package-lock.json`.

## Local installation

The commands below assume Bash on Linux, macOS or WSL, with Git, Python, Docker, Node.js and npm installed. The Python
interpreter must be compatible with the pinned dependencies. Install the system PostgreSQL client library (`libpq`) if
required by psycopg (on Fedora, `sudo dnf install libpq`).

### 1. Clone the repository and create a virtual environment

```bash
git clone https://github.com/valeri-ngo/vehicle-tracker-advanced.git
cd vehicle-tracker-advanced
python3.15 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If your compatible Python executable has a different name, use that executable instead of `python3.15`.

### 2. Configure environment variables

```bash
cp .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(64))'
```

Edit `.env`: replace `DB_KEY` with the generated Django secret and `DB_PASS` with a unique database password. Never
commit `.env` or use the example placeholders as production secrets.

| Variable                                                   | Local development value / purpose                                            |
|------------------------------------------------------------|------------------------------------------------------------------------------|
| `DB_KEY`                                                   | Generated Django signing key (not the database password)                     |
| `DJANGO_DEBUG`                                             | `True`                                                                       |
| `DJANGO_ALLOWED_HOSTS`                                     | `localhost,127.0.0.1`                                                        |
| `DJANGO_CSRF_TRUSTED_ORIGINS`                              | Empty for local development                                                  |
| `DB_NAME`                                                  | `vehicle_manager`                                                            |
| `DB_USER`                                                  | `vehicle_tracker_app`                                                        |
| `DB_PASS`                                                  | Your database password                                                       |
| `DB_HOST`                                                  | `127.0.0.1`                                                                  |
| `DB_PORT`                                                  | `5432`                                                                       |
| `DJANGO_HTTPS`                                             | `False`                                                                      |
| `DJANGO_HSTS_SECONDS`                                      | `0`                                                                          |
| `CELERY_BROKER_URL`                                        | `redis://127.0.0.1:6379/0`                                                   |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` | Optional production SMTP configuration; local email uses the console backend |

### 3. Start PostgreSQL and Redis

For a **new local installation** with no services already using ports 5432 and 6379, create the containers below. When
prompted, enter the same database password as in `.env`.

```bash
read -rsp 'Database password from .env: ' POSTGRES_PASSWORD; echo
export POSTGRES_PASSWORD
docker run -d --name vmt-postgres \
  -e POSTGRES_DB=vehicle_manager \
  -e POSTGRES_USER=vehicle_tracker_app \
  -e POSTGRES_PASSWORD \
  -p 127.0.0.1:5432:5432 \
  -v vmt-postgres-data:/var/lib/postgresql/data \
  postgres:16
unset POSTGRES_PASSWORD

docker run -d --name vmt-redis \
  -p 127.0.0.1:6379:6379 \
  redis:7-alpine

docker exec vmt-postgres pg_isready -U vehicle_tracker_app -d vehicle_manager
docker exec vmt-redis redis-cli ping
```

Wait until PostgreSQL accepts connections and Redis returns `PONG` before proceeding. If you already have PostgreSQL and
Redis, reuse them instead, ensuring the configured database and credentials exist. Container initialization variables
apply to a new PostgreSQL data directory, not an existing one. The local database role must be able to create the test
database when running Django tests.

### 4. Prepare the database

```bash
python manage.py migrate
python manage.py createsuperuser
```

Migrations initialize the subscription groups, permissions and predefined maintenance checklist items. The superuser can
manage users, assign VIP membership and administer the vehicle catalog.

### 5. Import the vehicle catalog

The application uses a separate reference dataset
from [vehicle-makes-models](https://github.com/gor3a/vehicle-makes-models). Download `vehicles.sqlite` from a
compatible [versioned release](https://github.com/gor3a/vehicle-makes-models/releases), or obtain `data/vehicles.sqlite`
from the upstream repository. Store it outside the application repository, for example in `~/vehicle-catalog-source/`.

```bash
python manage.py import_vehicle_catalog ~/vehicle-catalog-source/vehicles.sqlite
python manage.py normalize_vehicle_catalog --dry-run
python manage.py normalize_vehicle_catalog
```

The import reads the source SQLite database in read-only mode and loads the reference records into PostgreSQL. The
normalization command standardizes selected model names. Use the same source snapshot for repeatable installations: the
importer skips conflicting source IDs and is not a general catalog synchronization or update tool.

The dataset snapshot loaded in development and Railway production contains:

| Reference entity    | Records |
|---------------------|--------:|
| Vehicle brands      |     216 |
| Vehicle models      |   3,640 |
| Vehicle generations |   8,102 |
| Engine variants     |  31,520 |

Counts can differ with upstream releases. The exact upstream revision of this snapshot was not recorded. Some technical
specifications may be absent from the source data. Catalog import is optional for local use: the app falls back to
manual entry when the catalog is empty.

### 6. Build the frontend

```bash
npm ci
npm run build
```

For frontend development, `npm run dev` rebuilds Tailwind CSS when source files change.

### 7. Start the application

```bash
python manage.py check
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Register a regular account to use the application, or sign
into <http://127.0.0.1:8000/admin/> with the superuser created earlier.

### 8. Start background services

Open two additional terminals in the project directory and activate `.venv` in each.

**Terminal 2 — Celery worker**

```bash
celery -A config worker --loglevel=info
```

**Terminal 3 — Celery Beat**

```bash
celery -A config beat --loglevel=info
```

Document and maintenance reminder tasks run daily at 07:30 in the `Europe/Sofia` time zone. Redis, the worker and one
Beat scheduler must remain available for automatic reminders. Reminders are shown inside the application; SMTP is not
required for this feature.

## Subscription plans

Limits apply per account, not per vehicle, unless the resource is the number of registered vehicles.

| Feature                          |          Free |       VIP |
|----------------------------------|--------------:|----------:|
| Vehicles                         |             1 |        10 |
| Service records                  |            15 | Unlimited |
| Odometer entries                 |            30 | Unlimited |
| Custom maintenance items         |            10 | Unlimited |
| Vehicle documents                |             2 | Unlimited |
| Document reminders               |           Yes |       Yes |
| Custom document reminder periods |            No |       Yes |
| Maintenance schedules            | Not available | Unlimited |
| Read-only vehicle REST API       |            No |       Yes |

New users start on the Free plan. VIP access is assigned by the administrator through Django groups. Superusers are
exempt from subscription quotas. No payment processing is implemented.

## Project architecture

| Module          | Responsibility                                                            |
|-----------------|---------------------------------------------------------------------------|
| `accounts`      | Custom user model, authentication, subscription groups and dashboard      |
| `vehicles`      | Vehicle ownership, vehicle details and odometer history                   |
| `catalog`       | Vehicle reference data, dependent selection endpoints and import commands |
| `maintenance`   | Service records, scheduled maintenance and maintenance checklist items    |
| `documents`     | Document metadata and expiration settings                                 |
| `notifications` | In-app notifications and scheduled reminder tasks                         |
| `api`           | Read-only Django REST Framework endpoints                                 |
| `common`        | Shared quotas, mixins, helpers and template utilities                     |
| `config`        | Django settings, root URL configuration and Celery configuration          |

`templates/` contains shared layouts and components. App-specific templates live within the corresponding apps.
`assets/css/` contains the Tailwind entry point; `static/` contains compiled CSS, scripts and static assets.

## REST API

| Method | Endpoint              | Purpose                                |
|--------|-----------------------|----------------------------------------|
| GET    | `/api/vehicles/`      | List the authenticated user's vehicles |
| GET    | `/api/vehicles/<id>/` | Retrieve an owned vehicle              |

Both endpoints require authentication and VIP or superuser access. Responses include the registration number and VIN
when the owner has provided them. Ownership filtering applies even to superusers; requesting another user's vehicle by
ID returns `404`. The API does not accept writes. Sign in through the web application, then open the API endpoints in
the same browser session.

## Testing and quality checks

```bash
python -m pip install -r requirements-dev.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --plan
python manage.py test
ruff check .
python -m pip check
npm run build
git diff --check
```

The automated suite has **29 tests** covering accounts, vehicle and odometer behavior, documents and API access. All 29
passed before deployment. Separate local smoke checks verified that vehicle identification rejects duplicates with a
different letter case and that the API returns the new fields to the owner but returns `404` to another VIP user.

Tests require a working PostgreSQL connection and a database role allowed to create the test database.

## Production deployment

The [live demo](https://vehicle-tracker.up.railway.app/) runs on Railway. The web service runs Django under Gunicorn and
serves collected static assets through WhiteNoise. PostgreSQL stores application and catalog records. Redis is the
Celery broker. The web service, Celery worker and Celery Beat run as separate services.

### Railway configuration

1. Configure the web service with `DJANGO_DEBUG=False`, an independent `DB_KEY` and the production PostgreSQL
   connection. Use a hostname without a scheme in `DJANGO_ALLOWED_HOSTS`, and the full HTTPS origin in
   `DJANGO_CSRF_TRUSTED_ORIGINS`. Enable `DJANGO_HTTPS=True` after confirming HTTPS and trusted proxy handling.
2. Run `python manage.py migrate --noinput` as a web pre-deploy step and `python manage.py collectstatic --noinput`
   during the build. Build and commit the Tailwind CSS before deploying unless the build pipeline compiles it.
3. On a fresh database, create a superuser and import the catalog using the same management commands as in local setup.
   Import only the reference SQLite file, not a local application database or user records.
4. Configure the background services with Railway references for the private Redis connection (`CELERY_BROKER_URL`) and
   their required Django variables. The worker must use the same PostgreSQL database as the web service. Do not copy
   secret values into the repository or documentation.

| Background service | Start command                                             |
|--------------------|-----------------------------------------------------------|
| Worker             | `celery -A config worker --loglevel=INFO --concurrency=1` |
| Beat               | `celery -A config beat --loglevel=INFO`                   |

Run only one Beat replica. Do not add a separate Railway cron for the same tasks: the application already schedules both
at **07:30 Europe/Sofia**. Reminders are in-app and do not require SMTP.

### Deployment checks

The public site and admin login page respond over HTTPS. The production database has the vehicle identification
migrations and the catalog counts listed above. The worker connected to Redis and registered both reminder tasks, and
Beat started successfully. A scheduled end-to-end run in production has **not yet been verified**: check for Beat
dispatch and matching Worker success for both tasks after the next scheduled run. A successful task may report zero new
reminders if none are due.

For a new deployment, also run `python manage.py check --deploy` in the production environment and verify sign-in and a
form submission on the public hostname. HSTS subdomain coverage and preload are intentionally disabled; enable them only
after reviewing the deployment's domain and proxy configuration.

## Vehicle catalog data attribution

Reference vehicle data is derived from
the [vehicle-makes-models project](https://github.com/gor3a/vehicle-makes-models), which
credits [AutoEvolution](https://www.autoevolution.com/) as its upstream source. The upstream dataset is distributed
under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/); see
its [data license](https://github.com/gor3a/vehicle-makes-models/blob/main/LICENSE-DATA).

This application imports selected reference fields into Django models and normalizes selected model names. Refer to the
ODbL for the attribution, share-alike and access terms applicable to the adapted catalog. A catalog-only export is not
yet linked here. Any such export must be limited to reference data and exclude user records. The data license does not
establish a license for the application source code.

## Known limitations and future development

- Some vehicle specifications, including body type, are missing or incomplete in the upstream catalog.
- Dynamic vehicle photography is deferred pending a reliable generation-level image catalog and license handling.
- Fuel tracking, expanded analytics, API extensions and PWA support are planned improvements rather than implemented
  features.