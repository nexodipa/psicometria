import math
import random

import numpy as np
import pytest
from scipy import stats

import psicometria as ps


def random_data(n=60, k=6, seed=1):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        trait = rng.gauss(0, 1)
        out.append([round(trait + rng.gauss(0, 1), 3) for _ in range(k)])
    return out


# ---------- clásica ----------
def test_alpha_matches_numpy_formula():
    d = random_data()
    a = np.array(d)
    k = a.shape[1]
    expected = k / (k - 1) * (1 - a.var(axis=0, ddof=1).sum() / a.sum(axis=1).var(ddof=1))
    assert ps.cronbach_alpha(d) == pytest.approx(expected, abs=1e-12)


def test_alpha_parallel_items_is_one_and_known_value():
    assert ps.cronbach_alpha([[1, 2], [2, 3], [3, 4]]) == pytest.approx(1.0)
    # ítems no correlacionados: alfa = 0
    d = [[0, 0], [1, 0], [0, 1], [1, 1]]
    assert ps.cronbach_alpha(d) == pytest.approx(0.0)


def test_alpha_two_item_equals_spearman_brown_when_variances_equal():
    rng = random.Random(3)
    base = [rng.gauss(0, 1) for _ in range(200)]
    x = [b + rng.gauss(0, 1) for b in base]
    y = [b + rng.gauss(0, 1) for b in base]
    # estandarizar para igualar varianzas exactamente
    zx = (np.array(x) - np.mean(x)) / np.std(x, ddof=1)
    zy = (np.array(y) - np.mean(y)) / np.std(y, ddof=1)
    r = np.corrcoef(zx, zy)[0, 1]
    assert ps.cronbach_alpha(list(zip(zx, zy))) == pytest.approx(2 * r / (1 + r), abs=1e-9)


def test_corrected_item_total_matches_numpy():
    d = random_data()
    a = np.array(d)
    expected = [np.corrcoef(a[:, j], a.sum(axis=1) - a[:, j])[0, 1] for j in range(a.shape[1])]
    assert ps.corrected_item_total(d) == pytest.approx(expected, abs=1e-12)


def test_constant_item_gives_nan_not_crash():
    d = [[1, 2, 3], [1, 3, 4], [1, 4, 2], [1, 1, 5]]
    out = ps.corrected_item_total(d)
    assert math.isnan(out[0]) and not math.isnan(out[1])


def test_alpha_if_deleted_matches_recomputation():
    d = random_data(k=5)
    a = np.array(d)
    for j, got in enumerate(ps.alpha_if_deleted(d)):
        sub = np.delete(a, j, axis=1)
        k = sub.shape[1]
        exp = k / (k - 1) * (1 - sub.var(axis=0, ddof=1).sum() / sub.sum(axis=1).var(ddof=1))
        assert got == pytest.approx(exp, abs=1e-12)


def test_sem_and_spearman_brown_hand_values():
    assert ps.sem(15, 0.9) == pytest.approx(15 * math.sqrt(0.1))
    assert ps.sem(10, 1.0) == 0.0
    assert ps.spearman_brown(0.6, 2) == pytest.approx(0.75)
    assert ps.spearman_brown(0.75, 0.5) == pytest.approx(0.6)  # inversa
    assert ps.spearman_brown(0.5, 1) == pytest.approx(0.5)


def test_split_half_runs_and_corrects():
    out = ps.split_half(random_data(k=8))
    assert 0 < out["r_half"] < out["corrected"] <= 1


@pytest.mark.parametrize("bad", [[], [[1, 2]], [[1], [2]], [[1, 2], [3]], [[1, float("nan")], [2, 3]], [[1, "a"], [2, 3]], [[True, 1], [0, 1]]])
def test_alpha_rejects_malformed_matrices(bad):
    with pytest.raises(ValueError):
        ps.cronbach_alpha(bad)


def test_alpha_rejects_zero_total_variance():
    with pytest.raises(ValueError):
        ps.cronbach_alpha([[1, 1], [1, 1], [1, 1]])


def test_alpha_if_deleted_needs_three_items():
    with pytest.raises(ValueError):
        ps.alpha_if_deleted([[1, 2], [2, 3], [3, 5]])


# ---------- escalas ----------
def test_scale_conversions():
    assert ps.z_score(130, 100, 15) == pytest.approx(2.0)
    assert ps.t_score(130, 100, 15) == pytest.approx(70.0)
    assert ps.scaled_score(130, 100, 15) == pytest.approx(16.0)
    assert ps.standard_score(70, 50, 10) == pytest.approx(130.0)
    assert ps.from_z(-1, 100, 15) == pytest.approx(85.0)


def test_percentile_matches_scipy_and_roundtrips():
    for z in (-3, -1.5, 0, 0.3, 2, 3.2):
        assert ps.percentile(z) == pytest.approx(100 * stats.norm.cdf(z), abs=1e-9)
    for p in (0.5, 2.5, 50, 84.134, 97.5, 99.9):
        assert ps.z_from_percentile(p) == pytest.approx(stats.norm.ppf(p / 100), abs=1e-9)
        assert ps.percentile(ps.z_from_percentile(p)) == pytest.approx(p, abs=1e-9)
    assert ps.percentile(0) == 50


def test_observed_ci_95_uses_196():
    lo, hi = ps.observed_ci(100, 4)
    assert (lo, hi) == pytest.approx((100 - 1.959964 * 4, 100 + 1.959964 * 4), abs=1e-5)


def test_true_score_ci_hand_example():
    out = ps.true_score_ci(130, 100, 15, 0.9)
    assert out["estimate"] == pytest.approx(127.0)
    assert out["se"] == pytest.approx(4.5)
    assert out["lower"] == pytest.approx(127 - 1.959964 * 4.5, abs=1e-4)
    assert out["upper"] == pytest.approx(127 + 1.959964 * 4.5, abs=1e-4)
    # regresión a la media por debajo de la media también
    assert ps.true_score_ci(70, 100, 15, 0.9)["estimate"] == pytest.approx(73.0)
    assert ps.true_score_ci(130, 100, 15, 1.0)["se"] == 0.0


@pytest.mark.parametrize("fn,args", [
    (ps.z_score, (1, 0, 0)), (ps.z_score, (1, 0, -1)), (ps.percentile, (float("inf"),)),
    (ps.z_from_percentile, (0,)), (ps.z_from_percentile, (100,)), (ps.observed_ci, (1, 1, 1.0)),
    (ps.observed_ci, (1, 0)), (ps.true_score_ci, (1, 0, 1, 0)), (ps.true_score_ci, (1, 0, 1, 1.2)),
    (ps.sem, (10, 0)), (ps.spearman_brown, (0.5, 0)),
])
def test_invalid_arguments_raise(fn, args):
    with pytest.raises(ValueError):
        fn(*args)


# ---------- cambio fiable ----------
def test_rci_hand_example_and_direction():
    r = ps.rci(20, 10, 5, 0.8)
    assert r.s_diff == pytest.approx(5 * math.sqrt(0.2) * math.sqrt(2))
    assert r.rci == pytest.approx(-10 / (5 * math.sqrt(0.4)))
    assert r.reliable and r.direction == "mejoría"
    assert ps.rci(10, 20, 5, 0.8).direction == "empeoramiento"
    # escala donde más es mejor
    assert ps.rci(10, 20, 5, 0.8, higher_is_worse=False).direction == "mejoría"


def test_rci_threshold_boundary():
    s = 5 * math.sqrt(0.2) * math.sqrt(2)
    below = ps.rci(0, 1.95 * s, 5, 0.8)
    above = ps.rci(0, 1.97 * s, 5, 0.8)
    assert not below.reliable and below.direction == "sin cambio fiable"
    assert above.reliable
    assert ps.rci(0, 1.7 * s, 5, 0.8, level=0.90).reliable  # 1.645 < 1.7


def test_rci_rejects_perfect_reliability_and_bad_inputs():
    with pytest.raises(ValueError):
        ps.rci(1, 2, 5, 1.0)
    with pytest.raises(ValueError):
        ps.rci(1, 2, 0, 0.8)
    with pytest.raises(ValueError):
        ps.rci(1, 2, 5, 0.8, level=1.5)


# ---------- efecto ----------
def test_cohens_d_and_hedges_g():
    a = [5, 6, 7, 8, 9]
    b = [3, 4, 5, 6, 7]
    assert ps.cohens_d(a, b) == pytest.approx(2 / math.sqrt(2.5))
    assert ps.hedges_g(a, b) == pytest.approx(ps.cohens_d(a, b) * (1 - 3 / (4 * 10 - 9)))
    assert abs(ps.hedges_g(a, b)) < abs(ps.cohens_d(a, b))
    assert ps.cohens_d(b, a) == pytest.approx(-ps.cohens_d(a, b))


def test_cohens_d_matches_manual_numpy():
    rng = np.random.default_rng(0)
    a, b = rng.normal(0, 1, 40), rng.normal(0.5, 1.5, 55)
    pooled = math.sqrt(((40 - 1) * a.var(ddof=1) + (55 - 1) * b.var(ddof=1)) / (40 + 55 - 2))
    assert ps.cohens_d(list(a), list(b)) == pytest.approx((a.mean() - b.mean()) / pooled, abs=1e-12)


def test_effect_rejects_bad_groups():
    with pytest.raises(ValueError):
        ps.cohens_d([1], [1, 2])
    with pytest.raises(ValueError):
        ps.cohens_d([1, 1], [1, 1])
    with pytest.raises(ValueError):
        ps.cohens_d([1, float("nan")], [1, 2])
