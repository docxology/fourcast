# Changelog

All notable changes to `fourcast` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the version scheme
declared in `pyproject.toml`.

## [Unreleased]

## [2026.12.30] (planned)

### Changed

- Use calendar versions for software and working copies of the manuscript.
  The published paper stays at 0.7.0 with its original DOI and source revision.

### Fixed

- Read the API reference title from package metadata so checks work in named worktrees.
- `run.sh` now checks API documentation with `python3`, so the full standard check works without a `python` alias.

## [0.7.1] - 2026-12-26

### Added

- Public-repository standard surfaces: `docs/` documentation tree, task guides,
  manuscript configuration alignment, API reference, verification guide,
  citation/release metadata, and repository-local standard check scripts.
- Continuous integration standard-compliance checks alongside the project's own
  test gates.
