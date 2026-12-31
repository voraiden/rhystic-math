# Attribution and provenance

## Upstream project

Rhystic Math is derived from **[quant-trading-math](https://github.com/51bodila/quant-trading-math)** by [@51bodila](https://github.com/51bodila), released under the MIT License. The original copyright notice is kept unchanged in [LICENSE](LICENSE), and the full upstream Git history is preserved.

| | |
|---|---|
| Baseline commit | `19e52378e8ac499bd833d51c35bb6efbadf4315c` |
| Commit date | 2026-12-10 |
| Commits at baseline | 5 |
| Package version at baseline | 1.2.0 |

## Inherited from upstream

- The `qtmath` package, including the MCP server and `qtmath-check`
- The original test suite (226 tests at baseline)
- The level notes in `levels/`, the data in `data/`, the worked example in `examples/`
- The agent skill in `skills/`
- The formula sheet `assets/quant-math-sheet.png`, which carries the upstream author's handle
- The first version of the test workflow

Three of the five upstream commits carry a `Co-Authored-By: Claude` trailer, so the inherited work was itself developed with AI assistance.

Upstream also maintains an [interactive version of the sheet](https://quant-trading-math.fullist.dev). It is not part of this project.

## Rhystic contributions

Recorded individually in [docs/contributions.md](docs/contributions.md). To date they are project infrastructure only: branding, documentation, templates, packaging metadata, CI and a publication check. **No original mathematical result has been contributed yet.**

## AI-assisted development

The Rhystic Math setup (milestone M000) was produced by Anthropic's Claude (Opus 5.6 and Sonnet 5.6, via Claude Code) under the maintainer's direction, including the logo generator and these documents. The maintainer's note in the README was supplied by the maintainer.

AI assistance is disclosed for each contribution. AI-generated work is never presented as independently authored human work.

## Status of claims

| Category | Where it lives | Current state |
|---|---|---|
| Inherited implementations | `qtmath/`, `tests/` | Tests pass; mathematics not independently reviewed by Rhystic |
| Original contributions | `docs/contributions.md` | Infrastructure only |
| Derivations | `derivations/` | None yet |
| Verified experimental results | `benchmarks/` | None yet |
| Open questions | `research/open-questions.md` | Initial list |

A passing test shows that code matches the expected values written in the test. It does not show that the underlying model is correct or applicable.
