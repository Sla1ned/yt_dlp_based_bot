# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-12-01

### Changed
- `find_or_create_user()` now uses PostgreSQL `INSERT ... ON CONFLICT DO UPDATE` (UPSERT) instead of recursive retry-on-conflict logic. Existing users are not modified on conflict (only `id` is re-set, `subscription_until` is preserved).
- Payment handler (`process_successful_payment`) now has basic error protection: transient DB errors (`SQLSTATE 08/40/53/57`) trigger a single retry, non-transient errors (`22/23/42`) trigger a Stars refund.

### Fixed
- Retry in payment handler now uses `model_id` (the same entity as the original call) instead of `message.chat.id`.
- Refund now uses `user_id` consistently instead of `message.from_user.id`.

### Added
- MIT license (`LICENSE`).

## [1.0.0] - 2025-XX-XX

### Added
- Initial release: Telegram Stars subscription purchases (`/buy`), private and group payments.