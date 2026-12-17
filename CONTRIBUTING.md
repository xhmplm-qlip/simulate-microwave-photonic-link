# Contributing to Microwave Photonics for Codex

**English** · [简体中文](CONTRIBUTING.zh-CN.md) · [Overview](README.md) · [Research feedback](FEEDBACK.md)

A reproducible discrepancy is a useful contribution, even without a code change. For example, a gain check that changes when a CSV is rounded can often be reproduced with two rows and the expected tolerance.

## Report a result

1. Choose a [feedback form](FEEDBACK.md). For a trial ZIP you can also reply through the channel that supplied it. Include the version printed by `python scripts/doctor.py`.
2. Give the shortest command or prompt that shows the issue. Include the observed and expected results, units, reference planes, and the equation, instrument setting or source used for comparison.
3. Replace private measurements with synthetic data. Review `--share` output before posting. Remove local paths, device addresses, account details, unpublished designs and credentials.

## Propose a change

For the public repository, fork it, create a topic branch and open a pull request with one focused change. Describe the research question, your assumptions, the test you ran and the result. A small patch against the trial ZIP is also welcome through the original trial channel.

| Change | Evidence that helps reviewers |
| --- | --- |
| Link model or calculation | State optical and electrical reference planes, impedances, peak or RMS amplitudes, units and bandwidth. Include an independent calculation plus a boundary case. |
| Example or measured response | Provide a short synthetic trace, expected output and reproducible command. Label numerical simulations, simulator exports and measured data separately. |
| Skill selection | Supply natural English and Chinese prompts, the expected first guide and a nearby negative case. Compare the same model and client using the [test protocol](tests/trigger-cases.md). |
| Figure | Follow the [figure guide](references/figures.md). Verify both Times New Roman faces, units and readable labels at publication size. |

Keep the two language versions of user instructions in sync. Use material you can redistribute under the [MIT license](LICENSE). Link to vendor manuals, papers and third-party datasets at their sources. Keep installation packages, fonts, recordings and private `.osd` files outside the submission.

## Test from the skill root

Use Python 3.10 or later. The core suite uses synthetic inputs and the standard library. It does not launch OptiSystem or send prompts to a model.

```sh
python scripts/doctor.py
python -B -m unittest discover -s tests -v
python scripts/release.py
```

For a plotting change, install [the plotting dependency](requirements-plot.txt) and run `python scripts/doctor.py --plot`. For a COM change, state the simulator version and what you verified on a disposable project copy. Identify any untested platform in the pull request.

## Verify a trial ZIP you received

Keep the ZIP and its `.zip.sha256` file together. First check the digest as described in the [setup guide](docs/guide.md). If you extracted the skill next to the ZIP, open a terminal in the folder containing `SKILL.md`. The original archive is one level above it.

```sh
python scripts/release.py --verify ../simulate-microwave-photonic-link-v0.2.0-beta.2.zip
```

If you moved the folder, replace the argument with the actual ZIP path in quotes. This checks the digest and archive contents against the local source and runs the tests on a fresh extraction.

## Prepare a trial ZIP

Maintainers update [VERSION](VERSION), the first entry in [CHANGELOG.md](CHANGELOG.md), [CITATION.cff](CITATION.cff), [CITATION.bib](CITATION.bib) and the two README citations together. Use the trial date and actual version. If tagging, use `v` followed by the version. Review [release-files.txt](release-files.txt) whenever files change. Only listed files enter the ZIP.

Update the archive filename in both contribution guides. Run these commands in order. The first two require internet access for the citation validator and its pinned schema. The release command itself works offline.

```sh
python -m pip install check-jsonschema==0.40.0
python -m check_jsonschema --schemafile https://raw.githubusercontent.com/citation-file-format/citation-file-format/396f738fb025b1d8acdb02a56ffc923f95dc8999/schema.json --default-filetype yaml CITATION.cff
python scripts/release.py --plot --out dist
```

The command tests a fresh extraction before writing the archive and its adjacent `.sha256` file. It preserves existing files with different content. To recheck your build in `dist/`, run the command below.

```sh
python scripts/release.py --verify dist/simulate-microwave-photonic-link-v0.2.0-beta.2.zip
```

The [workflow](.github/workflows/check.yml) runs the core suite on Windows, macOS and Ubuntu, then validates the citation and tests the package. A manual run or a matching version tag retains the ZIP and checksum as workflow artifacts for 14 days. Publication is a separate decision.
