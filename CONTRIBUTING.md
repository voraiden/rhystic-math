# Contributing to Rhystic Math

Corrections, tests, derivations and clearly scoped functions are welcome.

## Setup

Follow the Development section of the [README](README.md).

## Before opening a pull request

1. `pytest -q` passes.
2. `python scripts/publication_check.py` passes.
3. The change follows the [mathematical standards](docs/math-standards.md).
4. A new contribution has an entry in [docs/contributions.md](docs/contributions.md).
5. `CHANGELOG.md` is updated.

## Honesty rules

- Say where code and mathematics come from. Cite sources.
- Disclose AI assistance: which tool, and which parts.
- Report results that were actually run, including failures and null results.
- No performance promises and no trading advice.

## Never commit

Credentials, private or licensed datasets, personal financial information or private notes. Keep local data in `local_data/` or `private/`, which Git ignores.

## Scope and compatibility

Do not rename or remove public `qtmath` functions without a deprecation note. Keep runtime dependencies to NumPy and SciPy unless there is a strong reason.

## Licensing

Contributions are accepted under the [MIT License](LICENSE).
