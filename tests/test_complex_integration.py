import pytest

from src.manager import Manager
from src.models import Bill, Parameters


def test_get_apartment_costs():
    manager = Manager(Parameters())

    assert manager.get_apartment_costs('A1', 2024, 3) is None
    assert manager.get_apartment_costs('apart-polanka', 2024, 3) == 0.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=300.0,
        type='gas'
    ))
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 2) == 300.0

    manager.bills.append(Bill(
        apartment='apart-other',
        date_due='2025-02-15',
        settlement_year=2025,
        settlement_month=1,
        amount_pln=999.0,
        type='rent'
    ))
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0


def test_apartment_costs_invalid_month():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, 13)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, 0)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2025, -1)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', month=1)

    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 12) == 0.0
