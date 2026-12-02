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



def test_tenants_settlements_three_tenants(manager):
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(settlements) == 3
    assert {s.tenant for s in settlements} == {'tenant-1', 'tenant-2', 'tenant-3'}
    for s in settlements:
        assert isinstance(s, TenantSettlement)
        assert s.apartment_settlement == 'apart-polanka'
        assert s.year == 2025
        assert s.month == 1
        assert s.bills_pln == pytest.approx(910.0 / 3)
        assert s.total_due_pln == pytest.approx(910.0 / 3)
        assert s.balance_pln == pytest.approx(-910.0 / 3)
    # udziały najemców sumują się do kosztów mieszkania
    assert sum(s.bills_pln for s in settlements) == pytest.approx(910.0)
    assert sum(s.balance_pln for s in settlements) == pytest.approx(apartment_settlement.total_due_pln)


def test_tenants_settlements_two_tenants(manager):
    del manager.tenants['tenant-3']
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(settlements) == 2
    assert {s.tenant for s in settlements} == {'tenant-1', 'tenant-2'}
    for s in settlements:
        assert s.bills_pln == pytest.approx(455.0)
    assert sum(s.bills_pln for s in settlements) == pytest.approx(910.0)


def test_tenants_settlements_one_tenant(manager):
    del manager.tenants['tenant-2']
    del manager.tenants['tenant-3']
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(settlements) == 1
    assert settlements[0].tenant == 'tenant-1'
    assert settlements[0].bills_pln == 910.0
    assert settlements[0].total_due_pln == 910.0
    assert settlements[0].balance_pln == -910.0


def test_tenants_settlements_no_tenants(manager):
    add_empty_apartment(manager)
    manager.bills.append(Bill(apartment='apart-empty', date_due='2025-02-10',
                              settlement_year=2025, settlement_month=1,
                              amount_pln=300.0, type='electricity'))
    apartment_settlement = manager.create_apartment_settlement('apart-empty', 2025, 1)

    assert apartment_settlement.total_bills_pln == 300.0
    assert manager.create_tenants_settlements(apartment_settlement) == []


def test_tenants_settlements_ignore_tenants_of_other_apartments(manager):
    add_empty_apartment(manager, 'apart-other')
    manager.tenants['tenant-4'] = Tenant(
        name='Obcy Najemca', apartment='apart-other', room='room-x',
        rent_pln=1000.0, deposit_pln=2000.0,
        date_agreement_from='2024-01-01', date_agreement_to='2024-12-31'
    )
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(settlements) == 3
    assert 'tenant-4' not in {s.tenant for s in settlements}


def test_tenants_settlements_month_without_bills(manager):
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 2)
    settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(settlements) == 3
    assert all(s.bills_pln == 0.0 for s in settlements)
    assert all(s.month == 2 for s in settlements)
