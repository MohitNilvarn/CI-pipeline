# Items API

A small FastAPI service with a production-grade GitHub Actions CI pipeline.

**New here? Read [CI_GUIDE.md](CI_GUIDE.md)**: it explains the whole pipeline from first principles.

## Run the same checks CI runs (locally)

```bash
uv sync                                  # create .venv and install everything from uv.lock
uv run ruff check .                      # lint
uv run ruff format --check .             # formatting
uv run mypy                              # type-check
uv run pytest                            # tests + coverage gate
docker build -t items-api:local .        # container build

# known-vulnerability scan of the locked dependencies
uv export --locked --no-emit-project --format requirements.txt --output-file requirements-audit.txt
uvx pip-audit@2.10.1 --strict --disable-pip --require-hashes --requirement requirements-audit.txt
```

## Run the API

```bash
uv run uvicorn app.main:app --reload
# open http://127.0.0.1:8000/docs
```
