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
