# CLAUDE.md

## What this project is

A data lakehouse on AWS built from the QueTren train feed (`https://quetren.com/map-trains.json`),
which reports trains in the AMBA (Buenos Aires metropolitan area).

- The source is unofficial and returns only a snapshot of the current state. There is no history endpoint.
- History is built by storing every raw JSON response together with its `updated_at` value.
- Raw JSON is partitioned by date.
- Ingestion logic must stay cloud-agnostic and separate from AWS-specific code, so it can be ported to GCP later.
  Keep the fetch/parse/validate logic free of AWS SDK calls; put storage and infrastructure adapters in their own modules.

## Stack

- AWS: S3 buckets for the bronze, silver and gold layers
- Terraform for all infrastructure
- Python 3.13
- ruff (lint and format), pytest (tests)
- GitHub Actions (CI)
- Open table format for silver: **not decided yet**. It will be chosen in an ADR. Do not assume Iceberg, Delta, Hudi or any other format.

## Commands

```sh
ruff check .
ruff format --check .
pytest
terraform fmt -check -recursive
terraform validate
```

Note: a Makefile will be added later. When it is added, keep this list and the Makefile targets in sync.

## Conventions

- All repo content is written in English: code, comments, docs, commit messages.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, ...).
- Use short-lived branches: `feat/`, `fix/`, `docs/`, `chore/`.
- Never commit to `main`. Every change goes through a pull request.
- Pull request and issue bodies follow the templates in .github/. When creating them with gh, reproduce the template sections.
- Data layers are bronze → silver → gold. Do not skip layers.
- Infrastructure changes are made only through Terraform. No changes in the AWS console.
- Every non-trivial decision gets an ADR in `docs/adr/NNNN-title.md`.
- No secrets in the repo. Only `.env.example` is committed.

## Rules for Claude

- The owner is learning Terraform and AWS. Explain new concepts briefly before using them.
- Propose a plan and wait for approval before any change that touches more than 3 files or any infrastructure.
- Never run `terraform apply`, `terraform destroy` or `git push` without explicit confirmation.
- Never read or write secrets (`.env`, `*.tfvars`, `*.tfstate`, credentials).
- `.env.example` may be read and edited. It holds variable names only, never real values.
- Development machine: Windows. Use PowerShell syntax in shell commands.
- After each task, give a five-line summary:
  1. What changed
  2. Why
  3. How to verify
  4. Risks
  5. What to log in the status sheet
