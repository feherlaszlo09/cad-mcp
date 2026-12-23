# CAD MCP – instructions for Claude Code

MCP server (Python ≥3.10, MCP SDK v2, ezdxf) that creates, edits, checks and exports AutoCAD drawings
(DXF; DWG via ODA File Converter), mainly for Hungarian road design (KÉ-K). The target platform is
macOS only (no Windows support planned); the test suite also runs on Linux.
Start with `ATVETEL.md` (handover, priorities, open items) and `TELEPITES.md` (install, live-bridge plan).

## Commands

- Setup: `./install.sh --no-register` (macOS), or `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`.
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/`. Run the full suite after every change.
  Expect 102 passed, 1 skipped (the DWG round trip skips without ODA or a desktop session).
- Coverage proof: `.venv/bin/python coverage/check_coverage.py`, run after a **full, unfiltered** test
  run. Only that run writes `coverage/ops_tested.json`. The check fails if any operation has no
  passing test, or if `coverage/commands.csv` names an operation that doesn't exist.
- Single test: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_road.py -k stationing`.
- Smoke-start the server: `PYTHONPATH=src .venv/bin/python -c "import cad_mcp.server as s; s.build_server()"`.
- Test drawings for real AutoCAD: `.venv/bin/python scripts/make_test_pack.py --dwg` (checklist: `TESZTLISTA.md`).
  `--dwg` needs the ODA File Converter; without it every drawing fails, so leave the flag off to get DXF + PNG.
- Examples: `.venv/bin/python examples/demo_road.py` (also `demo_floorplan.py`, `demo_junction.py`).
  They overwrite the tracked DXF/PNG/PDF files in `examples/`; run `git restore examples` unless you mean to update them.
- Package: `.venv/bin/python scripts/make_package.py --forbid "$USER"`.
  If `$USER` is empty (e.g. in a container), the personal-data check is skipped: pass the name explicitly.
- No linter or formatter is configured; don't add one unless asked.

## Architecture

- Every call goes through `src/cad_mcp/server.py` → `execute(tool, operation, args, drawing)`.
- Operations are registered with `@op("tool", "name", mutates=...)` (`src/cad_mcp/core.py`, `OPS`);
  the open drawing is an ezdxf `Drawing` in `Ctx.doc`. Operations live in `src/cad_mcp/ops_*.py` by topic.
- An operation's docstring becomes its help text in the tool, which the model reads. Keep it to one
  precise line covering the argument shapes (e.g. `points=[[x,y],...]`).
- Modules/profiles: `src/cad_mcp/modules.py`. A tool's operations land in the tool's module by
  default. Use `OP_MODULE`/`HALADO` to move an op elsewhere (e.g. advanced → `halado`).
- New operations need a test (the `cad` fixture in `tests/conftest.py`: `cad("draw", "line", start=..., end=...)`)
  and, if they map to an AutoCAD command, a row in `coverage/commands.csv` (`;`-separated).
- Live AutoCAD bridge (planned): new `@op("live", ...)` operations; see `TELEPITES.md` and the "live"
  rows of `coverage/commands.csv`.
- Env vars: `CAD_MCP_WORKDIR`, `CAD_MCP_MODULES`, `CAD_MCP_ALLOW_PYTHON`, `CAD_MCP_ODA_PATH`,
  `CAD_MCP_UNDO_LEVELS`, `CAD_MCP_KRESZ_DIR`, `KRESZ_CONTACT`.

## Code style

- Code, identifiers, comments and docstrings are in English; the domain terms used as module and
  profile names stay Hungarian (`ut`, `kozmu`, `kek` …).
- Every module except `__init__.py` and `__main__.py` starts with `from __future__ import annotations`. Use the helpers in `core.py`
  (`vec`, `vecs`, `finish`, `pick_props`) and don't re-implement them.
- Errors the model should see: raise `CadError` (an MCP `ToolError`) with a clear message.
- Lines are long (~120 chars); match the surrounding file's style.

## Rules

- Never invent standard values (e-UT, KRESZ, MSZ). Limits come only from an official source with a
  page reference (`assets/eut`); otherwise the designer supplies them as parameters.
- No personal data (names, e-mails, machine names) in the code or package; the KRESZ fetch contact
  is read only from the `KRESZ_CONTACT` environment variable.
- Write a failing test for a reported AutoCAD bug before fixing it.
- ODA File Converter needs a desktop session: it fails inside a sandbox or over SSH; use DXF there.
- User-facing docs (README, TELEPITES, TESZTLISTA, ATVETEL, `coverage/REPORT.md`) are in Hungarian.
- When you bump the version, change both `pyproject.toml` and `src/cad_mcp/__init__.py`, and update the
  version in ATVETEL and the counts (operations, tests) in README/ATVETEL if they changed.
- Don't commit a `coverage/REPORT.md` whose only change is the date.
