"""psicometria: utilidades psicométricas sin dependencias externas."""
from .change import RciResult, rci
from .classical import alpha_if_deleted, corrected_item_total, cronbach_alpha, sem, spearman_brown, split_half
from .effect import cohens_d, hedges_g
from .scales import (
    from_z,
    observed_ci,
    percentile,
    scaled_score,
    standard_score,
    t_score,
    true_score_ci,
    z_from_percentile,
    z_score,
)

__version__ = "0.1.0"
__all__ = [
    "RciResult", "rci", "alpha_if_deleted", "corrected_item_total", "cronbach_alpha", "sem",
    "spearman_brown", "split_half", "cohens_d", "hedges_g", "from_z", "observed_ci", "percentile",
    "scaled_score", "standard_score", "t_score", "true_score_ci", "z_from_percentile", "z_score",
]
