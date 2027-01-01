# Release Checklist

The workflow [Release](../../.github/workflows/release.yml):

- computes the version from the types of the commits since the last tag;
- writes this version into `pyproject.toml` and `CITATION.cff`, commits both files and tags the commit `v<version>`;
- builds the distributions and attaches them to the GitHub release;
- starts the workflow of the conda package.

No step of this checklist edits a version or creates a tag by hand, since the workflow performs both.

## Required

- [ ] Print the version of the release with `semantic-release --config config/tools/releaserc.toml version --print`.
- [ ] Rename the heading `## [Unreleased]` of `CHANGELOG.md` to `## [<version>] - <date>`, with the printed version and the date of the dispatch.
- [ ] Run the checks of the workflow [CI](../../.github/workflows/ci.yml) in the environment `metaplasmos`:
  - `black --check --config config/tools/black.toml src/ tests/`;
  - `pylint --rcfile=config/tools/pylintrc.ini src/metaplasmos/`;
  - `mypy --config-file config/tools/mypy.ini src/`;
  - `pytest tests/`. This command also runs the examples of the guide.
- [ ] Verify that `LICENSE` matches the license of `pyproject.toml`.
- [ ] Check that `docs/internals/architecture.md` describes the modules of the release.
- [ ] Push the commits, then dispatch the workflow Release with the bump `auto`, on the date of the changelog section.

## Recommended

- [ ] Verify the badges and the URLs of the README.
- [ ] Install the wheel attached to the GitHub release in an empty environment, and run `metaplasmos info`.
