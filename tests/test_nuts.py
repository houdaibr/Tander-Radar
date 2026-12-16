from tenderradar.collector.nuts import DEPARTMENT_TO_NUTS, to_nuts


def test_to_nuts_translates_departments():
    departments = ["31", "6", "20A"]
    codes = to_nuts(departments)
    expected = ["FRJ23", "FRL03", "FRM01"]
    assert codes == expected


def test_to_nuts_keeps_an_unknown_code():
    departments = ["978"]
    codes = to_nuts(departments)
    expected = ["978"]
    assert codes == expected


def test_every_department_has_its_own_code():
    assert len(DEPARTMENT_TO_NUTS) == 101
    assert len(set(DEPARTMENT_TO_NUTS.values())) == 101
