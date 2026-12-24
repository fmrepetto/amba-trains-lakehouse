# ADR 0001: Raw storage and ingestion cadence

## Context

- Source: `https://quetren.com/map-trains.json`. Unofficial, snapshot-only (no history endpoint),
  no published terms of use and no documented rate limits. Data is credited to Trenes Argentinos.
- Measured on 2026-12-22 and 2026-12-23 (overnight):
  - `updated_at` changes every ~198 s (intervals of 3m18s to 3m20s across 5 intervals).
  - The content hash changes exactly when `updated_at` changes, never in between.
  - Polling every 1 minute returned ~2 duplicates out of every 3 requests.
- Requirement: history is built by storing every raw response, unmodified.
- Requirement: the design must be portable to GCP. Fetch/parse logic must not depend on AWS SDK
  calls; storage is an adapter.

## Decision

1. Store the raw JSON exactly as received in the bronze S3 bucket, partitioned by date.
2. Build the object key from the source's `updated_at`. Writes are idempotent: a duplicate
   response overwrites the same key with identical content.
3. Poll every 3 minutes (180 s, below the ~198 s refresh period), so no snapshot is missed and
   about 1 in 11 requests is a duplicate. That is roughly 480 requests per day.
4. Keep cloud-specific code (S3 writes, scheduler) in adapters, separate from the fetch logic.

Open point (not decided here): partition by the `updated_at` date in UTC or in
`America/Argentina/Buenos_Aires`.

- UTC: standard, no ambiguity, matches cloud tooling defaults; but one local service day
  (which runs past midnight) is split across two partitions.
- Buenos Aires time: partitions match the local service day and how users think about it; but
  it ties storage layout to a timezone rule that could change, and needs care in every consumer.

## Alternatives considered

- **Poll every 1 minute:** no loss, but ~3x the requests to an unofficial source and ~2/3 duplicates.
- **Poll every 5 minutes:** fewer requests, but about 1 in 3 snapshots is missed.
- **Key by request time instead of `updated_at`:** simpler, but stores duplicates and loses the
  event time.
- **Parse and store only selected fields:** smaller, but loses the raw source and breaks
  reprocessing and schema-drift analysis.
- **Compress objects (gzip) in bronze:** lossless; one evening snapshot went from 55,204 to
  6,696 bytes (~8.2x smaller, ~88 MB/month instead of ~0.7 GB). Rejected for now: the saving is
  small at this volume and it changes the stored format. Revisit if volume grows.

## Consequences

- Storage growth (measured):
  - Overnight snapshot (few trains running): 1,407 bytes.
  - Evening snapshot (2026-12-23, ~20:17 local time): 55,204 bytes with 111 trains
    (~497 bytes per train).
  - Upper bound: ~436 snapshots/day x 55 KB = ~24 MB/day, ~0.7 GB/month. The real average will
    be lower because of hours without service.
- Rush-hour and weekend snapshot sizes are still to be measured.
- The 3-minute interval only guarantees no loss while the refresh period stays above 180 s plus
  scheduler jitter. It will be revalidated with a daytime or weekend measurement.
- Source outage: the source can go down, change, or block us at any time. Gaps in bronze cannot be
  backfilled because there is no history endpoint. Failures must be logged so gaps are visible.
- Schema drift: the unofficial schema may change without notice. Storing raw responses keeps
  every version, so silver can detect and handle drift later.
- Portability: moving to GCP means writing a new storage adapter and scheduler, not new fetch logic.

## Status

Proposed. To be marked Accepted after the polling interval and snapshot size are re-measured at
rush hour and on a weekend.
