# amba-trains-lakehouse

[![CI](https://github.com/fmrepetto/amba-trains-lakehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/fmrepetto/amba-trains-lakehouse/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Summary

A data lakehouse on AWS built from the QueTren train feed for the Buenos Aires metropolitan
area (AMBA). The source only returns the current state, so every raw snapshot is stored to build
the history the source does not provide. Data moves through bronze, silver and gold layers, and
all infrastructure is defined as code with Terraform. The project is at an early stage: the
repository currently holds the project skeleton, CI and the first design decision.

## Architecture

An architecture diagram is planned for milestone M1. The intended flow is below.
**Everything in this list is planned, not built yet.**

1. EventBridge Scheduler triggers the ingestion on a fixed interval.
2. A Lambda function (Python) fetches the feed.
3. S3 bronze stores each raw JSON snapshot, unmodified and partitioned by date.
4. Silver holds cleaned, typed data in an open table format (not decided yet; to be chosen in an ADR).
5. Gold holds aggregated metrics.

## Data source and terms of use

- Feed: <https://quetren.com/map-trains.json>
- Unofficial feed that returns a snapshot of the current state only, with no history endpoint.
- No published terms of use and no documented rate limits. Data is credited to Trenes Argentinos.
- Covers only Trenes Argentinos lines (Belgrano Norte and Urquiza are not included).
- Polling is kept low: every 3 minutes (see [ADR 0001](docs/adr/0001-raw-storage-and-ingestion-cadence.md)).
- Raw data is not committed to this repository.

## Quickstart

Requires Python 3.13.

```sh
git clone https://github.com/fmrepetto/amba-trains-lakehouse.git
cd amba-trains-lakehouse
```

Create and activate a virtual environment:

```powershell
# Windows (PowerShell)
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS (Bash)
python3.13 -m venv .venv
source .venv/bin/activate
```

Install the development dependencies and run the checks (the same ones CI runs):

```sh
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

## Design decisions

- [ADR 0001: Raw storage and ingestion cadence](docs/adr/0001-raw-storage-and-ingestion-cadence.md):
  store raw JSON unmodified in bronze, keyed by the source's `updated_at`, and poll every
  3 minutes. Status: proposed.

## Cost

- A monthly budget alert of 10 USD is defined. It will be moved into Terraform.
- Estimated raw storage upper bound: about 0.7 GB per month, uncompressed (from ADR 0001).
- Real costs will be documented in `docs/cost.md` (milestone M6).

## Results

None yet. Metrics computed from the gold layer will be published here.

## Roadmap

| Milestone | Due date   | Description                         |
|-----------|------------|-------------------------------------|
| M1        | 2027-01-15 | API explored and initial diagram    |
| M2        | 2027-01-29 | Automated ingestion to bronze       |
| M3        | 2027-02-12 | Infrastructure modules documented   |
| M4        | 2027-02-26 | Silver layer queryable with SQL     |
| M5        | 2027-03-12 | Gold layer with 2-3 metrics         |
| M6        | 2027-03-26 | Costs documented                    |
| M7        | 2027-04-09 | CI/CD complete                      |
