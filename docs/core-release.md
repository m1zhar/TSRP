# TSRP Core release procedure

The CI build generates a wheel, a source distribution and `SHA256SUMS` from the reviewed commit. View the [Core workflow](../.github/workflows/core.yml) for the build-tool pins. From a clean checkout with Python 3.12 and those versions installed, run:

```bash
export SOURCE_DATE_EPOCH="$(git log -1 --format=%ct)"
python -m build --no-isolation
```

Reproducibility is checked across two clean source trees using the same interpreter, platform, build tooling and source timestamp. Download artifacts only from the successful run for the reviewed revision. Inspect wheel contents, metadata and source licence before distributing.

## Owner-approved Trusted Publishing setup

1. Complete [ownership and licence review](licence-proposal.md). Confirm the distribution name during publication preparation. A PyPI pending publisher does not reserve a name.
2. Create protected `testpypi` and `pypi` GitHub environments with approval and a tag policy matching reviewed `core-v*` release tags.
3. Register a pending Trusted Publisher with PyPI and TestPyPI for owner `m1zhar`, repository `TSRP`, workflow filename `publish-core.yml` and the matching environment.
4. In the approved release change, adapt the [inactive publishing workflow](../.github/publish-core.yml.example) to `.github/workflows/publish-core.yml`. Build and test the tagged tree in an unprivileged job. Reuse artifacts in a protected publish job with `id-token: write`. Use a full-SHA-pinned PyPA publishing action with the selected index. Match version to tag and verify the checksum manifest before upload.
5. Verify the TestPyPI artifact in a clean environment with approved dependencies, then repeat approval for PyPI. Save the tag, CI run, checksums and publishing attestation with release notes.

[PyPI guidance for pending Trusted Publishers](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
