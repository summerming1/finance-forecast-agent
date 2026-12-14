"""Frozen *input* precision for the twenty Oct 2026 simulation exercises.

Only used by the legacy grouped exercise builder. Different BLAS reductions
change a few low bits, which otherwise change every fact ID downstream.
See docs/REPLAY_CHECKS.md for provenance. Never use for measured research.
"""
import math

# Keys are complete synthetic price-path identities, not model or case IDs.
_ARCHIVE = {
    "e0f7c9117ba4b7f93c0b5c34b83abb2de3a1c4411384529bb69796d8f89790e8": 0.9314320861015205,
    "26838459bf3e238dc1aacaf5bc973943d8b69ee457a1b02810d4a900d4e0a434": 0.4423675835047709,
    "10803d5ccf4279e8b8c321492c255ae4c3586d2f8e9d5a39e2b2e8610bcf72b4": 0.4423675835047709,
    "3cb8bed02b04e0f06319afc7615660e29a2d09f0937dd38187f3aed416998368": 0.4423675835047709,
    "676831f349f6c630101436b2ccb1fd334b8de4cce8dd0bf09cd7dbe9d9d58966": 0.4423675835047709,
    "2dd169f0d90cd1eee95ec0a9ea9a70e4e5ab3028ef967024115f414b88a59994": 0.10192785110862766,
    "d7b81c02398196259b1719ab147693f87667be7b4f05d03ae7eed872c7b8e1a6": 0.4790580708724,
    "1246ed62f31a64a52415e6c74f7b251bb60f0adfea31c05425dc424975ae4503": 0.4838735470177865,
    "c8c38aa77e1c1930d82e46b6bd5e003af7d140e4bc9bde328dbd6cdb9e402053": 0.49264633638825667,
    "39f43c3d184b1f33e54b447caa337d1e63b171113f69cc7ac96a5a7623ab65fa": 0.556502652275119
}


def archived_pearson(path_id: str, computed: float) -> float:
    original = _ARCHIVE.get(path_id)
    if original is None:
        raise ValueError("Unregistered synthetic path in frozen exercise")
    if (type(computed) is not float or not math.isfinite(computed)
            or abs(computed - original) > 32 * math.ulp(original)):
        raise ValueError("Synthetic Pearson differs beyond BLAS rounding")
    return original
