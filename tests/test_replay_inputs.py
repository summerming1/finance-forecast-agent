"""Replay the original inputs, never alter measured results or old digests."""
import math

import prepare_legacy_checks as assets
import pytest
from frozen_synthetic_pearson import archived_pearson
from test_grouped_v2_contract import frozen


@pytest.mark.parametrize("index", [1, 2])
def test_coefficient_bound_to_archive_and_rejects_drift(index):
    _, prompt = frozen(f"{index}_canonical_input")
    result = next(iter(prompt["evidence_research"]["evidence"].values()))["result"]
    path = result["synthetic_input_identity"]
    x = result["correlation"]["pearson"]
    assert archived_pearson(path, math.nextafter(x, 0.0)) == x
    for candidate in [None, True, float("nan"), float("inf"), x + 33 * math.ulp(x)]:
        with pytest.raises(ValueError):
            archived_pearson(path, candidate)
    with pytest.raises(ValueError):
        archived_pearson("other", x)


def test_legacy_setup_no_overwrite_and_no_implicit_download(tmp_path, monkeypatch):
    monkeypatch.setattr(assets, "urlopen", lambda *a, **kw: pytest.fail("unexpected network"))
    path, url, digest = next(assets.assets())
    with pytest.raises(FileNotFoundError):
        assets.ensure(tmp_path, path, url, digest, False)
    target = tmp_path / path
    target.parent.mkdir(parents=True)
    target.write_bytes(b"local changes")
    with pytest.raises(ValueError, match="intact"):
        assets.ensure(tmp_path, path, url, digest, True)
    assert target.read_bytes() == b"local changes"
