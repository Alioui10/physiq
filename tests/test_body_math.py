import pytest

from app.services.body_math import BodyStats, bmi_body_fat, category, combine, relative_fat_mass


def test_formulas():
    assert relative_fat_mass(BodyStats("male", 25, 180, 80, 90)) == pytest.approx(24)
    assert relative_fat_mass(BodyStats("female", 25, 180, 80, 90)) == pytest.approx(36)
    assert relative_fat_mass(BodyStats("male", 25, 180, 80)) is None
    assert bmi_body_fat(BodyStats("male", 25, 180, 80)) == pytest.approx(19.2, abs=0.1)


def test_waist_separates_people_with_the_same_photo_reading():
    lean = combine(16, "high", False, BodyStats("male", 25, 180, 75, 78)).value
    heavy = combine(16, "high", False, BodyStats("male", 25, 180, 100, 108)).value
    assert heavy - lean > 4


def test_bmi_barely_counts_for_muscular_people():
    stats = BodyStats("male", 28, 180, 98)
    assert combine(10, "high", True, stats).value < 12.5


def test_disagreement_lowers_confidence_and_widens_range():
    agree = combine(24, "high", False, BodyStats("male", 25, 180, 80, 90))
    disagree = combine(10, "high", False, BodyStats("male", 25, 180, 80, 90))
    assert agree.confidence == "high" and disagree.confidence == "low"
    assert disagree.high - disagree.low > agree.high - agree.low


def test_category_depends_on_sex():
    assert category(22, "male") == "Acceptable"
    assert category(22, "female") == "Fitness"
    assert category(40, "female") == "Obese"
