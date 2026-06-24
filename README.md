# ModelPulse

Production-grade **ML Monitoring, Drift Detection, Alerting and Observability** platform.

> ModelPulse is **not** a training platform. Models are assumed to already exist and be
> deployed elsewhere. ModelPulse owns model registration, inference ingestion, monitoring,
> drift detection, alerting, reporting and observability only.

## Architecture at a glance

Batch-first monitoring. Drift is computed over time windows, triggered by **Airflow
schedules** or **on-demand via the API**. No streaming drift detection in v1.

```
React (TS, Recharts) -> FastAPI -> {PostgreSQL, MinIO/S3, Prometheus}
                                        ^
                          Airflow (scheduled) + API (manual) -> MonitoringOrchestrator
```

Layered clean architecture under `backend/src/modelpulse/app`:

| Layer            | Responsibility                                              | May import        |
| ---------------- | ----------------------------------------------------------- | ----------------- |
| `api`            | HTTP presentation, request/response schemas, composition    | all lower layers  |
| `application`    | Cross-domain use cases                                      | domains, core     |
| `domains`        | Domain contracts, repository ports, domain services         | core              |
| `infrastructure` | Adapters: ORM, repositories, Evidently, artifact store, auth | domains, core     |
| `core`           | Config, logging, enums, constants, exceptions, ports        | (nothing internal)|

Boundaries are **enforced in CI** via `import-linter` and architecture tests.

### Storage split

- **PostgreSQL** — metadata, metrics, alerts, monitoring runs, report summaries.
- **MinIO (local) / S3 (prod)** — datasets, Evidently HTML, large JSON report artifacts.

### Authentication

Single organization. **JWT** for dashboard users, **API keys** for model producers and
ingestion services. No multi-tenant RBAC in v1.

## Quality gate (day one)

```bash
make install   # editable install + pre-commit hooks
make check     # ruff + mypy(strict) + import-linter + pytest
```

## Status

Phase 0 — scaffolding, contracts, interfaces and boundaries. No business logic yet.
