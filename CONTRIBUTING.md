# Contributing

Keep changes focused on the skills-only ChatGPT package. Preserve its identity,
source attribution, and the existing evidence and authorization boundaries.
Do not add hooks, provider dependencies, telemetry, or hosted integrations as
part of a documentation change.

Python 3.10 or newer is sufficient for validation. From the repository root:

```bash
python3 tools/validate_plugin.py
python3 -m unittest discover -s tests -v
python3 tools/package_plugin.py
```

CI also runs `python3 tools/package_plugin.py --check-downloads`. It fails when
the package differs from the published ZIP of the same version. That is the
guard working. A pull request that changes the package merges together with its
release: set a new version in `plugin.json`, run
`python3 tools/package_plugin.py --output downloads`, and update the version and
link in `README.md`, `docs/INSTALL.md`, `docs/SUBMISSION.md` and `CHANGELOG.md`.
Add a line for the version to `provenance.json` before the build. Until the new
version has its own record in `docs/releases/`, those files and
`docs/VERIFICATION.md` must say that it has not been tested in ChatGPT.
Never rebuild the ZIP of a version that is already published.

The ZIP has `plugin.json` at its root. Development tools and repository files
remain outside it. Keep secrets and private data out of code, test fixtures,
issues, and generated archives. Use synthetic examples for regression tests.

Describe the user-visible change and the checks you ran. For privacy and
security concerns, follow [Support](SUPPORT.md) and [Security](SECURITY.md).

When you add or change an outside fact, link its source beside it and record
both in `docs/facts-ledger.json` with the date you read the source.
`python3 tools/check_facts.py` lists the facts that are due for a new read.
