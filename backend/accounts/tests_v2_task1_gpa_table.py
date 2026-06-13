"""
Task 1 — GPA Conversion Table
==============================

Tests for `grade_to_gpa_points()` and the `GRADE_TO_GPA_SCALE` constant
that must be added to `accounts/models.py`.

All tests in this file must FAIL until the implementation is in place.
Once the implementation is complete, all tests must PASS without modifying
any assertion here.

Plan reference: plan.md § Task 1
Test plan reference: plan_test.md § Task 1 — GPA Conversion Table
"""

import pytest

# ---------------------------------------------------------------------------
# Import under test — will raise ImportError until Task 1 is implemented.
# ---------------------------------------------------------------------------

from accounts.models import grade_to_gpa_points  # noqa: E402


# ---------------------------------------------------------------------------
# Boundary / happy-path tests
# ---------------------------------------------------------------------------


class TestGradeToGpaPointsBoundaries:
    """Verify every tier boundary in GRADE_TO_GPA_SCALE returns the correct
    GPA points value."""

    # top of the highest tier
    def test_grade_to_gpa_points_100_returns_4(self):
        assert grade_to_gpa_points(100) == 4.0

    # exact lower bound of 4.0 tier
    def test_grade_to_gpa_points_95_returns_4(self):
        """plan_test: test_grade_to_gpa_points_95_returns_4"""
        assert grade_to_gpa_points(95) == 4.0

    # exact upper bound of 3.7 tier
    def test_grade_to_gpa_points_94_returns_3_7(self):
        assert grade_to_gpa_points(94) == 3.7

    # exact lower bound of 3.7 tier
    def test_grade_to_gpa_points_90_returns_3_7(self):
        assert grade_to_gpa_points(90) == 3.7

    # 3.3 tier
    def test_grade_to_gpa_points_85_returns_3_3(self):
        assert grade_to_gpa_points(85) == 3.3

    def test_grade_to_gpa_points_89_returns_3_3(self):
        assert grade_to_gpa_points(89) == 3.3

    # 3.0 tier
    def test_grade_to_gpa_points_80_returns_3_0(self):
        assert grade_to_gpa_points(80) == 3.0

    def test_grade_to_gpa_points_84_returns_3_0(self):
        assert grade_to_gpa_points(84) == 3.0

    # 2.7 tier
    def test_grade_to_gpa_points_75_returns_2_7(self):
        assert grade_to_gpa_points(75) == 2.7

    def test_grade_to_gpa_points_79_returns_2_7(self):
        assert grade_to_gpa_points(79) == 2.7

    # 2.3 tier
    def test_grade_to_gpa_points_70_returns_2_3(self):
        assert grade_to_gpa_points(70) == 2.3

    def test_grade_to_gpa_points_74_returns_2_3(self):
        assert grade_to_gpa_points(74) == 2.3

    # 2.0 tier
    def test_grade_to_gpa_points_65_returns_2_0(self):
        assert grade_to_gpa_points(65) == 2.0

    def test_grade_to_gpa_points_69_returns_2_0(self):
        assert grade_to_gpa_points(69) == 2.0

    # 1.7 tier
    def test_grade_to_gpa_points_60_returns_1_7(self):
        assert grade_to_gpa_points(60) == 1.7

    def test_grade_to_gpa_points_64_returns_1_7(self):
        assert grade_to_gpa_points(64) == 1.7

    # 1.3 tier
    def test_grade_to_gpa_points_55_returns_1_3(self):
        assert grade_to_gpa_points(55) == 1.3

    def test_grade_to_gpa_points_59_returns_1_3(self):
        assert grade_to_gpa_points(59) == 1.3

    # 1.0 tier
    def test_grade_to_gpa_points_50_returns_1_0(self):
        assert grade_to_gpa_points(50) == 1.0

    def test_grade_to_gpa_points_54_returns_1_0(self):
        assert grade_to_gpa_points(54) == 1.0

    # 0.0 tier — plan_test: test_grade_to_gpa_points_49_returns_0
    def test_grade_to_gpa_points_49_returns_0(self):
        """plan_test: test_grade_to_gpa_points_49_returns_0"""
        assert grade_to_gpa_points(49) == 0.0

    # absolute minimum
    def test_grade_to_gpa_points_0_returns_0(self):
        assert grade_to_gpa_points(0) == 0.0


# ---------------------------------------------------------------------------
# Invalid input — must raise ValueError
# ---------------------------------------------------------------------------


class TestGradeToGpaPointsInvalidInput:
    """Verify that out-of-range inputs raise ValueError (not silently produce
    a wrong result)."""

    # plan_test: test_grade_to_gpa_points_invalid_low
    def test_grade_to_gpa_points_negative_one_raises(self):
        """plan_test: test_grade_to_gpa_points_invalid_low"""
        with pytest.raises(ValueError):
            grade_to_gpa_points(-1)

    # plan_test: test_grade_to_gpa_points_invalid_high
    def test_grade_to_gpa_points_101_raises(self):
        """plan_test: test_grade_to_gpa_points_invalid_high"""
        with pytest.raises(ValueError):
            grade_to_gpa_points(101)

    def test_grade_to_gpa_points_large_negative_raises(self):
        with pytest.raises(ValueError):
            grade_to_gpa_points(-999)

    def test_grade_to_gpa_points_very_large_raises(self):
        with pytest.raises(ValueError):
            grade_to_gpa_points(200)


# ---------------------------------------------------------------------------
# v1 isolation — existing v1 response shape must be unchanged
# ---------------------------------------------------------------------------


class TestV1AccountsResponseShapeUnchanged:
    """Regression guard: verify that adding grade_to_gpa_points to accounts/models.py
    does not alter any v1 response shape.

    This test is intentionally lightweight — it just checks the import side
    does not break the module.  The full v1 contract is tested in the existing
    tests.py which must continue to pass (verified by running pytest --tb=short).
    """

    def test_grade_to_gpa_points_importable_from_accounts_models(self):
        """The function must live in accounts.models — not a utility file."""
        from accounts.models import grade_to_gpa_points as fn  # noqa: F401

        assert callable(fn)

    def test_grade_scale_constant_importable(self):
        """GRADE_TO_GPA_SCALE must also be importable (used by refresh_gpa in Task 3)."""
        from accounts.models import GRADE_TO_GPA_SCALE  # noqa: F401

        assert isinstance(GRADE_TO_GPA_SCALE, list)
        assert len(GRADE_TO_GPA_SCALE) > 0

    def test_grade_scale_tuples_have_three_elements(self):
        """Every entry is (min, max, points)."""
        from accounts.models import GRADE_TO_GPA_SCALE

        for entry in GRADE_TO_GPA_SCALE:
            assert len(entry) == 3, f"Expected 3-tuple, got {entry!r}"

    def test_grade_scale_covers_full_0_to_100_range(self):
        """The scale must be gapless across 0–100."""
        from accounts.models import GRADE_TO_GPA_SCALE

        covered = set()
        for min_score, max_score, _ in GRADE_TO_GPA_SCALE:
            covered.update(range(min_score, max_score + 1))
        assert covered == set(range(0, 101)), "GRADE_TO_GPA_SCALE has gaps or holes"
