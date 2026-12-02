# Comic Sol Studio

Comic Sol Studio is the browser distribution of [Comic Sol](https://github.com/wenn-id/comicsol).
It plans, generates, and QAs a comic project, then exports a private PDF or a portable
archive. It also exposes a [WebMCP tool surface](docs/webmcp-tools.md) so a browser agent
can create and revise a comic through the page.

Studio is a thin FastAPI application around the deterministic Comic Sol engine. It does
not contain the engine. It installs the engine as the `comic-sol` wheel. The canonical
project gateway calls it through the declared public integration surface,
`comic_sol_product.engine_api`.

The three production Web runtime adapters for archive upload/export, HTTP raster
handling, and generation validation now consume the declared `engine_api` surface; they
no longer load private Engine modules through `comic_sol_product.cli`. The
`ENGINE_COMMIT` currently points to the candidate head of Engine PR #533 so the
isolated wheel workflow can validate the seven new exports before upstream acceptance.
After that PR is merged, replace this candidate pin with the resulting upstream merge
commit. The test suite still uses a few engine-internal modules for fixture construction
and low-level contract tests; those test-only dependencies are not shipped in the Web
wheel. The public API transition remains release-blocked until the pinned Engine commit
contains the new exports and the isolated wheel test suite passes.

## Engine pin

[`ENGINE_COMMIT`](ENGINE_COMMIT) pins the exact `wenn-id/comicsol` commit that Studio is
built and tested against. CI checks out that commit, builds the engine wheel from it,
installs it, and only then builds and tests Studio. To move to a newer engine, update
`ENGINE_COMMIT` (and the `comic-sol==` pin in `pyproject.toml` if the engine version
changed) in its own pull request.

## Local setup

Python 3.11, from the repository root. Use `-macos-` or `-windows-` lock names on those
platforms, and `.venv\Scripts\python.exe` on Windows.

```bash
python -m venv .venv
git clone https://github.com/wenn-id/comicsol.git .engine
git -C .engine checkout "$(cat ENGINE_COMMIT)"
.venv/bin/python -m pip install --require-hashes -r requirements/locks/web-linux-x86_64.txt
.venv/bin/python -m pip install --require-hashes -r .engine/requirements/locks/base-linux-x86_64.txt
(cd .engine && ../.venv/bin/python -m build --no-isolation --wheel -o dist)
.venv/bin/python -m pip install --no-deps .engine/dist/comic_sol-*.whl
.venv/bin/python -m pip install --no-deps -e .
```

Run the single-user loopback Studio:

```bash
.venv/bin/python -m comic_sol_web
```

Run the test suite and quality gates:

```bash
.venv/bin/python -m unittest discover -s tests -p "test_*.py"
.venv/bin/python -m ruff check comic_sol_web tests tools
.venv/bin/python -m mypy comic_sol_web tests
```

## Documentation

- [User guide](docs/index.md)
- [Provider matrix](docs/providers.md)
- [WebMCP tool surface](docs/webmcp-tools.md)
- [Security and privacy](docs/security.md)
- [Deployment](docs/deployment.md)
- [Rollback and recovery](docs/rollback.md)
- [Live evidence collection framework](docs/live-evidence.md)

## History

Studio was developed inside `wenn-id/comicsol` under `web/` and split into this
repository with its history preserved. Issues and pull requests before the split
(for example #251, #268, #321) live in the engine repository.

## License

MIT. See [LICENSE](LICENSE).
