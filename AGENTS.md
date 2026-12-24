# ovos-skill-mark1-ctrl

An OpenVoiceOS skill that controls the eyes and the mouth of a Mycroft Mark 1 by voice. It sends `enclosure.*` bus messages. A PHAL plugin moves the hardware.

## Map

| Path | Content |
| :--- | :--- |
| `__init__.py` | `EnclosureControlSkill`: intent handlers, animations, colour and brightness code |
| `locale/<lang>/` | `.intent`, `.dialog`, `.voc`, `.entity` files and `skill.json` |
| `pyproject.toml` | dependencies, the `test` extra, the entry point, package data |
| `version.py` | the version, which the release workflows write |
| `test/unittests/` | handler and locale tests |
| `test/end2end/` | routing and effect tests, golden and negative utterances |
| `docs/` | user and developer pages, `check_examples.py` |

## Setup and tests

The commands follow `.github/workflows/`. The install command below is not editable, so install again after a source change.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow '.[test]'
.venv/bin/pytest test/unittests      # build-tests.yml, coverage.yml
.venv/bin/pytest test/end2end        # ovoscope.yml
uvx ruff@0.15.22 check .             # lint.yml, which pins this release
python3 docs/check_examples.py       # compares the doc tables with the source
```

`build-tests.yml` installs the system packages `swig` and `libfann-dev`.

## Rules that tests and workflows enforce

- The skill does not load without a Mark 1. A test sets `ovos_i2c_detection.is_mark_1` to return `True` before it imports the skill.
- Each `eye_color.intent` uses `{color:color}`, never a bare `{color}`.
- A locale with `direction.entity` places `{direction}` in `blink.intent`.
- Each value of `direction.entity` is in `left.voc` or in `right.voc`. No word is in both.
- `locale/` holds no `.value` and no `.list` file.
- `locale/en-US/brightness.intent` uses `{brightness}`, and `color.entity` lists red, blue and green.
- `locale/en-US/` must exist (`skill-check.yml`).
- At least 95 % of the routing checks reach the expected intent (`ovoscope_min_routing_rate` in `pyproject.toml`). The rows are in `test/end2end/golden_utterances_*.jsonl` and `negative_utterances_en-US.jsonl`.

## Docs

Run `python3 docs/check_examples.py` after a change to an intent file, a dialog, a setting, an enclosure call or the brightness code.
