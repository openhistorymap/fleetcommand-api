# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Django 6.0 project (`fleetcommand`) backing fleetcommand.org — a Star Trek starship/character/era reference database. A single app, `core`, holds all models, the REST API, and the MCP server. Versions are pinned in `requirements.txt`; the Dockerfile is self-contained on `python:3.13-slim` (no longer depends on the `ofdistantworlds/vectors_reqs` base image).

## Common commands

```bash
# Run dev server
python manage.py runserver

# DB migrations (SQLite db.sqlite3 is committed and used as the data source)
python manage.py makemigrations
python manage.py migrate

# Custom management commands (in core/management/commands/)
python manage.py import_tsm      # imports tsm.tsv into Ship/ShipModel
python manage.py generate_mqtt

# Container build/push (production)
./build.sh   # docker buildx build -t ofdistantworlds/fleetcommand . && docker push
```

Production runs under Hypercorn ASGI: `hypercorn fleetcommand.asgi:application -b 0.0.0.0:80 -w 10` (see `Dockerfile`). The image installs `requirements.txt` directly on `python:3.13-slim`.

There is no test suite (`core/tests.py` is empty) and no linter configured.

## Architecture

Three surfaces are exposed from one Django app:

1. **Django Admin** at `/admin/` — primary editorial UI. `core/admin.py` wires up `nested_inline` admins so editors can edit a ship and its measures, references, attestations, and decks in one form.
2. **REST API** at `/api/` via `django-ninja` 1.x — defined in `core/views.py`. `NinjaAPI()` is exported as `api` and mounted in `fleetcommand/urls.py`. Schemas are `ModelSchema` subclasses; in ninja 1.x they use `class Meta` with `fields = ...` (NOT `class Config` / `model_fields`). `ShipSchema` composes nested relations (measures, references, attested, images). The `/ships/{id}` resolver in `ShipSchema.resolve_measures` unions per-instance measures with per-model measures, preferring instance values — preserve this when adding new measure-like relations.
3. **MCP server** at `/` via `django-mcp-server` (`mcp_server.urls`) — defined in `core/mcp.py`. Each `ModelQueryToolset` subclass exposes one model as a queryable MCP tool. Server config lives in `DJANGO_MCP_GLOBAL_SERVER_CONFIG` in settings (`stateless: True`, name "Star Trek StarFleet Command").

### Domain model (core/models.py)

The schema models a starship database with three layers of granularity:

- **Class layer**: `ShipModel` (a class like Constitution-class), with `subclass_of` self-FK for variants, `refits` self-FK for refit lineage, `Era` M2M, `ShipOperator` FK, M2M `ShipBuildingFacility`. `ShipModelMeasure`/`ShipModelFeature` attach class-level stats.
- **Instance layer**: `Ship` (a specific vessel like USS Enterprise NCC-1701), FK to `ShipModel`, `renaming_of` self-FK. `ShipInstanceMeasure`/`ShipInstanceFeature` attach instance-level stats that override the class. `ShipAttested` records canonical sightings (date, lonlat, status). `ShipReference`/`ShipModelReference` link to external wikis via `LinkSource`.
- **Profile layer**: `ShipProfile` (a stat preset like "explorer" or "warship") with `ShipProfileMeasure` rows, attachable to ships and preferred by classes.

Other domains: `Character` + `CharacterEvent` (timeline of character appearances tied to ships/planets/other characters), `Species` + traits/classifications, `DeckDescriptor` with `ShipModelDeck`/`ShipDeck` for deck plans (image + JSON deck/walls/styling).

`ShipMeasure` is a measure type definition (key, label, unit, sta flag); the actual values live on the instance/model/profile join tables. The `sta` boolean on several models flags Star Trek Adventures (TTRPG) data.

UUID primary keys are used on most user-facing entities via `new_uuid()`; join tables use the default BigAutoField.

### Settings to be aware of

`fleetcommand/settings.py` is checkout-as-is dev config: `DEBUG=True`, hardcoded `SECRET_KEY`, `ALLOWED_HOSTS=["*"]`, `CORS_ALLOW_ALL_ORIGINS=True`, SQLite at `BASE_DIR/db.sqlite3`. Production deployment relies on the same file — be careful changing it. `CSRF_TRUSTED_ORIGINS` includes `*.fleetcommand.org` and `localhost:9323`.
