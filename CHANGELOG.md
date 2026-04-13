# Changelog

## [1.1.0] - 2026-04-13

### Added
- Global rotating log system (`src/logging_utils.py`) with file output under `%LOCALAPPDATA%/AdobeLauncher/logs`.
- Favorites support in Program Manager and UI card context menu.
- Pin/unpin recent programs support.
- Bilingual UI support (`English` / `简体中文`) with runtime switching in Settings.
- New Settings dialog with actions:
  - Clear cache
  - Clear recent history
  - Open logs folder
  - Restore hidden programs
  - Change UI language
- Search enhancements:
  - Subsequence matching
  - Initials matching (e.g., `app` -> `Adobe Premiere Pro`)
  - Score-based fuzzy ranking
- Unit tests for program manager search/favorites/category behavior.
- `requirements-dev.txt` for build-only dependencies.

### Changed
- Program launch now uses `subprocess.Popen([path], shell=False)` for safer execution.
- Scan thread no longer mutates manager state directly; main thread applies scan results.
- Cache system upgraded:
  - `CACHE_VERSION` bump to `2`
  - Registry fingerprint signature validation
  - TTL validation retained (30 days)
- Main window redesigned for v1.1 workflows:
  - All / Favorites / Recent views
  - Unified data refresh path
  - Better status messaging
- Build flow updated to install runtime and dev dependencies separately.
- Project package metadata updated to version `1.1.0`.
- Installer and file version metadata updated to `1.1.0`.

### Fixed
- Reduced risk of stale cache being used after installation changes.
- Fixed multiple encoding/label inconsistencies by standardizing touched files to UTF-8 and English UI text in edited components.

### Developer Notes
- New tests: `tests/test_program_manager.py`
- Commands used:
  - `python -m compileall -q src main.py tests`
  - `python -m unittest discover -s tests -p "test_*.py"`
