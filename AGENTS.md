# AGENTS.md

## Scope & Purpose
1. This document governs the entire repository at `/Users/dany/Documents/projects/Sandbox/blinkpy2026/blinkpy`.
2. Apply these rules to every file unless a future nested `AGENTS.md` overrides them.
3. Use this guide when adding code, docs, scripts, or configuration.
4. Re-read this file before each task to stay aligned.
5. No Cursor (`.cursor/` or `.cursorrules`) or Copilot rules exist in this repo as of this writing.
6. When editing files in new subdirectories, check for additional `AGENTS.md` files and obey the most specific scope.

## Environment & Tooling Basics
7. Required Python: 3.9+ (project targets 3.9-3.14; default `pyproject` target is 3.12).
8. Create a virtual environment before installing dependencies: `python3 -m venv venv && source venv/bin/activate`.
9. Install base deps with `pip install -r requirements.txt` and test extras with `pip install -r requirements_test.txt`.
10. For editable installs run `pip install -e .` to mirror production package behavior.
11. Use `pip install python-dotenv` if scripts rely on `.env` secrets as described in `README.md`.
12. Store secrets only in `.env` or `blink_creds.json`; never commit them.

## Build, Lint, and Test Commands
13. Full tox matrix: `tox` (runs `build`, `py39`, `py310`, `py311`, `py312`, `lint`).
14. Run the default pytest suite directly: `pytest --timeout=30 --durations=10 --cov=blinkpy --cov-report term-missing`.
15. Run a single test module: `pytest tests/path/test_file.py`.
16. Run a single test by name: `pytest tests/path/test_file.py -k test_name`.
17. Run with markers or keywords as needed; all tests live under `tests/`.
18. Use tox for the primary supported interpreter: `tox -e py312`.
19. For specific CPython versions run `tox -e py39` or similar.
20. Coverage XML generation: `tox -e cov` (installs package, produces `coverage.xml`).
21. Build artifacts: `tox -e build` (cleans `build/ dist/`, runs `python -m build`, installs generated wheel, and exercises `py.test tests`).
22. Lint suite: `tox -e lint` (executes `ruff`, `black --check`, and `rst-lint`).
23. Individual lint command: `ruff check blinkpy tests blinkapp`.
24. Auto-format with `black blinkpy tests blinkapp` when changes are safe to reflow.
25. RST linting: `rst-lint README.rst CHANGES.rst CONTRIBUTING.rst`.
26. Remember `pytest.ini` suppresses `DeprecationWarning`; add targeted filters if new warnings appear.

## Test Data & Credentials
27. Test suite expects Blink API credentials handled via `blink_creds.json`; never include actual secrets in tests.
28. Use mocks/fakes where possible; prefer `pytest` fixtures over inline credential handling.
29. Sample helper scripts (`login.py`, `save.py`, `live_view.py`) expect `.env` presence—avoid hardcoded values.
30. Regenerate `found_cameras.py` via `python get_camera_names.py` when scripts rely on camera lists.

## Repository Layout Highlights
31. Core library: `blinkpy/`.
32. Additional tooling: `blinkapp/`, `blinksync/`, `cre3/`, and root-level helper scripts.
33. Docs: `README.md`, `README.rst`, `API.md`, `doc/user_manual.md`, plus change logs.
34. PyPI metadata: `pyproject.toml`, `MANIFEST.in`, and `blinkpy.egg-info/`.
35. Configuration: `tox.ini`, `pytest.ini`, `pylintrc`, `codecov.yml`.

## Import & Module Guidelines
36. Use absolute imports from `blinkpy` when referencing core modules.
37. Group imports as: standard library, third-party, local (`blinkpy`), then application scripts.
38. Separate groups with a single blank line.
39. Prefer explicit imports over wildcard (`from module import name`, not `*`).
40. Keep import side effects minimal; perform configuration inside functions.
41. Delay heavy imports (e.g., async video streaming libs) until needed to keep CLI startup fast.

## Formatting & Static Analysis
42. Default line length is 88 characters (per `pyproject.toml` and Black default).
43. Run `black` before committing unless formatting change is undesired; do not fight formatter output.
44. Ruff is authoritative for lint rules; align code with `tool.ruff` configuration.
45. Notable Ruff enforcement: docstrings (`D`), pycodestyle (`E/W`), pylint subsets (`PL*`), logging format, try/except best practices, and modern typing (`UP` subset minus ignored rules).
46. Ruff ignores include docstring blank-line quirks, `E731`, certain pylint false positives, and pyupgrade rules `UP006/UP007/UP015/UP017/UP038`.
47. Keep McCabe complexity ≤ 25 unless justified; refactor long functions proactively.
48. Use `ruff --fix` cautiously; verify changes when applying automatic fixes.
49. For files excluded in future `per-file-ignores`, document the rationale in PR descriptions.

## Docstrings & Comments
50. Public modules, classes, and functions should have descriptive docstrings even though some docstring style rules are relaxed.
51. Place short imperative summaries on the first docstring line whenever possible.
52. Use Google- or NumPy-style sections consistently inside a file; do not mix styles.
53. Keep comments actionable; prefer clarifying *why* rather than *what*.
54. Avoid inline `# noqa` unless citing concrete Ruff codes (enforced via `PGH004`).

## Types & Naming
55. Type hints are encouraged but not required everywhere; when adding hints, follow PEP 484 syntax.
56. Use `list[str]`/`dict[str, Any]` forms (per Python 3.9+) instead of `typing.List` unless compatibility demands otherwise.
57. Do not force `typing.Optional[T]`; prefer `T | None` unless readability suffers (pyproject ignores `UP006/UP007`).
58. Class names: PascalCase; functions/methods: snake_case; constants: UPPER_SNAKE.
59. Avoid one-letter variable names except for short-lived loop indices.
60. Keep module-level names descriptive; `N815` ensures class-scope attributes are snake_case.
61. When exposing async APIs, suffix with `_async` only if synchronous variants exist.

## Error Handling
62. Favor `TypeError` for invalid argument types (per `TRY004`).
63. Chain exceptions using `raise ... from err` where context matters (Ruff `B904`).
64. Log actionable error messages using structured logging; the lint suite allows f-strings in logging (`G004` ignored) but prefer lazy formatting for performance-sensitive paths.
65. Avoid catching broad `Exception` unless re-raising with context; document reasoning.
66. For retryable Blink API calls, centralize logic inside helpers rather than duplicating try/except blocks across scripts.
67. Surface user-facing errors through click/argparse exit codes as appropriate for CLI scripts.

## Async & I/O Guidelines
68. Many helper scripts interact with the Blink API asynchronously; use `asyncio.run` or event-loop aware libraries.
69. Await network calls; do not block event loops with synchronous file I/O.
70. When downloading media, stream responses to disk to avoid large memory spikes.
71. Keep timeouts explicit (`timeout=` kwargs or `asyncio.wait_for`) instead of relying on defaults.
72. Reuse HTTP sessions to minimize login overhead; respect existing rate-limit helpers in `blinkpy/api` modules.

## Configuration & Secrets
73. Configuration precedence: CLI args → environment variables → `.env` defaults → `blink_creds.json` cache.
74. Never print credentials or tokens to stdout; scrub logs before committing.
75. Regenerate `homescreen-*.json` fixtures using official apps; keep sanitized copies only.
76. When adding new config values, update both `.env` documentation and `doc/user_manual.md`.

## Testing Philosophy
77. Tests live in `tests/` and should mirror package structure.
78. Prefer pytest fixtures over `unittest.TestCase`.
79. Keep tests deterministic; record HTTP fixtures if live calls are unavoidable.
80. Use `pytest --maxfail=1` locally when iterating on failing suites for faster feedback.
81. Record long-running test durations with `--durations=10` (already default) to spot regressions.
82. Clean up temp files under `tmp/` or `pytest` fixtures; do not leave artifacts in the repo root.
83. When adding new scripts, create smoke tests or CLI tests if feasible.

## Documentation Standards
84. Update both Markdown and RST docs when user-facing behavior changes.
85. For README badges or install instructions, keep fork-specific notes aligned with upstream.
86. Use `rst-lint` before pushing doc-heavy PRs.
87. Keep changelog entries in `CHANGES.rst` plus `CHANGELOG.md` when shipping notable features.
88. Mention credential handling in docs whenever new scripts need them.

## Git & PR Workflow
89. Follow semantic commit messages (imperative mood, short summary).
90. Do not commit secrets or large binaries; add `.gitignore` entries if new artifacts appear.
91. Keep PRs focused; split large refactors from behavior changes.
92. Reference issues when available and explain testing performed in PR descriptions.
93. Run `tox -e lint` and at least one targeted test env before requesting review.
94. Attach log snippets only when necessary and sanitize them.

## Dependency Management
95. Primary dependencies live in `requirements.txt`; keep them pinned where the file already pins versions.
96. Testing/dev extras live in `requirements_test.txt`; update both files when bumping versions.
97. Avoid adding heavy dependencies unless critical; prefer stdlib or existing libs.
98. Use `pip install --upgrade <pkg>` within a throwaway virtualenv before proposing dependency upgrades.
99. When editing dependencies, update `pyproject.toml` metadata if classifiers or Python version support changes.

## Scripts & CLI Conventions
100. Root-level scripts (`login.py`, `save.py`, `live_view.py`, `get_camera_names.py`, `found_cameras.py`) should stay executable via `python script.py` without packaging.
101. Use `argparse` or click for additional CLI arguments rather than manual `sys.argv` parsing.
102. Provide helpful `--help` output and defaults mirroring doc instructions.
103. Log progress using `print` or logging consistently; avoid mixing both styles in the same script.
104. Keep async entry points guarded with `if __name__ == "__main__":` to avoid side effects during imports.

## Logging & Telemetry
105. Use the standard `logging` module; configure loggers under `blinkpy` namespace.
106. Default log level should remain INFO for scripts, WARNING for library usage.
107. When adding new modules, register loggers at module scope (`LOGGER = logging.getLogger(__name__)`).
108. Avoid noisy debug logs in library code unless gated behind settings.

## Performance Considerations
109. Cache session tokens where Blink allows; reuse `Blink` client objects.
110. Avoid redundant API calls; leverage provided summary endpoints.
111. When working with video downloads, stream chunks and flush to disk incrementally.
112. Profile suspicious code paths with `cProfile` or `py-spy` before optimizing.

## Data Handling
113. Ensure JSON payloads stay snake_case to match API responses.
114. Validate critical fields before use; fail fast if required keys are missing.
115. When persisting metadata, prefer `Path` APIs and ensure directories exist.
116. Respect timezone handling; `pyproject` ignores `UP017`, but document UTC/local conversions explicitly.

## Async Streaming Utilities
117. `live_view.py` proxies video streams; keep socket handling non-blocking.
118. Cleanly close aiohttp or websocket sessions in `finally` blocks.
119. Provide configurable ports and enforce sensible defaults (e.g., 8080).

## Contribution Etiquette
120. Keep forks rebase-friendly; avoid rewriting shared history.
121. Document any manual Blink API reverse-engineering findings in `doc/`.
122. When forking upstream changes, highlight deviations in README and changelog entries.
123. Seek consensus before removing legacy APIs relied upon by scripts.

## Release Process
124. Tag releases after verifying `tox -e build` output installs cleanly.
125. Update version in `pyproject.toml` and mention the fork-specific delta in release notes.
126. Verify wheels upload to private indexes if needed before public release.

## Troubleshooting
127. If tox environments fail to create, delete `.tox` and retry.
128. Use `pip cache purge` when dependency resolution becomes inconsistent.
129. For SSL or Blink API issues, ensure system CA certificates are up to date.
130. Network throttling issues can be mitigated by spacing requests or using `aiohttp` session limits.

## Security Practices
131. Never check in real Blink usernames, passwords, or tokens.
132. Mask sensitive values in logs (`****` pattern) before printing.
133. Review dependencies for known CVEs before upgrading.
134. Use `pip install --require-hashes` in CI if reproducibility becomes critical.

## File & Directory Hygiene
135. Keep generated artifacts (`build/`, `dist/`, `*.egg-info`, `video/`) out of source control.
136. Use `.gitignore` entries for new temporary directories.
137. Delete `__pycache__` directories when debugging import issues but do not commit deletions unless necessary.

## Review Checklist Before Submitting Code
138. Run targeted tests (`pytest tests/path/test_file.py`) plus at least one tox env.
139. Run `tox -e lint` and fix formatting or lint issues.
140. Update docs (`README.md`, `doc/user_manual.md`, changelog) for user-visible changes.
141. Confirm no secrets or large binaries were introduced.
142. Ensure new modules include docstrings, type hints where helpful, and logging.
143. Double-check import grouping and remove unused imports.

## Communication & Collaboration
144. Leave clear TODOs with issue references (`TODO(#123): ...`) if deferring work.
145. Prefer descriptive PR titles and keep descriptions scoped to a single concern.
146. Highlight breaking changes prominently in PR summaries.
147. Mention manual testing steps taken (e.g., "Tested `python live_view.py` with local camera").

## Final Notes
148. Treat this file as living documentation—update when commands or conventions change.
149. When creating new submodules, add nested `AGENTS.md` files if specialized rules are required.
150. When in doubt, align with upstream `fronzbot/blinkpy` conventions and document any intentional deviations here.
