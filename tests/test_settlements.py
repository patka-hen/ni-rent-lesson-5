import pytest

from src.manager import Manager
from src.models import ApartmentSettlement, Apartment, Bill, Parameters, Tenant, TenantSettlement


@pytest.fixture
def manager():
    return Manager(Parameters())


def add_empty_apartment(manager, key='apart-empty'):
    manager.apartments[key] = Apartment(
        key=key, name='Empty', location='Testowa 1', area_m2=40, rooms={}
    )


def test_apartment_settlement_with_bills(manager):
    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)

    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_bills_pln == 910.0   
    assert settlement.total_rent_pln == 0.0           
    assert settlement.total_due_pln == -910.0        


def test_apartment_settlement_without_bills_in_month(manager):
    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 2)

    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.month == 2
    assert settlement.total_bills_pln == 0.0
    assert settlement.total_due_pln == 0.0


def test_apartment_settlement_counts_only_given_month_and_apartment(manager):
    manager.bills.append(Bill(apartment='apart-polanka', date_due='2025-03-10',
                              settlement_year=2025, settlement_month=2,
                              amount_pln=200.0, type='gas'))
    manager.bills.append(Bill(apartment='apart-other', date_due='2025-02-10',
                              settlement_year=2025, settlement_month=1,
                              amount_pln=500.0, type='rent'))

    assert manager.create_apartment_settlement('apart-polanka', 2025, 1).total_bills_pln == 910.0
    assert manager.create_apartment_settlement('apart-polanka', 2025, 2).total_bills_pln == 200.0
    assert manager.create_apartment_settlement('apart-polanka', 2025, 2).total_due_pln == -200.0


def test_apartment_settlement_for_unknown_apartment(manager):
    assert manager.create_apartment_settlement('A1', 2025, 1) is None


def test_apartment_settlement_invalid_month(manager):
    with pytest.raises(ValueError):
        manager.create_apartment_settlement('apart-polanka', 2025, 13)
