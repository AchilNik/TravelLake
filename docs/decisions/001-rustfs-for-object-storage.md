# 001: RustFS for the data lake

**Date:** 2026-12-26 · **Status:** accepted

## Context
The plan was to use MinIO as local, S3-compatible storage for bronze and silver. When we set it up, the MinIO GitHub repository was archived (last release October 2025) and its official images on Docker Hub and Quay could no longer be pulled.

## Decision
Use RustFS, pinned to version 1.1.0. Our code uses only the standard S3 API.

## Alternatives
- **SeaweedFS:** actively developed and more mature, but its setup differs more from MinIO.
- **Chainguard's MinIO image:** the smallest change, but still built on an archived project.

## Consequences
- Active development, an Apache-2.0 licence and a web console.
- RustFS is a young project. The risk is acceptable for small, local data that can be ingested again.
- Settings are named `S3_*`, not after a product, so replacing the storage later should mainly affect `docker-compose.yml` and `.env`.
