from src.models import Apartment, ApartmentSettlement, Bill, Parameters, Tenant, TenantSettlement, Transfer


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True

    def get_apartment_costs(self, apartment_key: str, year: int | None = None, month: int | None = None) -> float | None:
        """Suma rachunków mieszkania.

        - year i month podane -> rachunki z danego miesiąca,
        - tylko year -> rachunki z całego roku,
        - bez year -> rachunki z całej historii.
        Zwraca None, gdy mieszkanie nie istnieje.
        """
        if month is not None and not 1 <= month <= 12:
            raise ValueError(f"Nieprawidłowy miesiąc: {month}")
        if month is not None and year is None:
            raise ValueError("Podano miesiąc bez roku")
        if apartment_key not in self.apartments:
            return None
        return sum(
            bill.amount_pln
            for bill in self.bills
            if bill.apartment == apartment_key
            and (year is None or bill.settlement_year == year)
            and (month is None or bill.settlement_month == month)
        )

    def create_apartment_settlement(self, apartment_key: str, year: int, month: int) -> ApartmentSettlement | None:
        """Rozliczenie mieszkania za dany miesiąc.

        Bilans (total_due_pln) = suma przelewów - suma rachunków.
        Przelewy zostaną uwzględnione w kolejnym kroku, na razie wynoszą 0.
        """
        total_bills = self.get_apartment_costs(apartment_key, year, month)
        if total_bills is None:
            return None
        total_rent = 0.0
        return ApartmentSettlement(
            apartment=apartment_key,
            year=year,
            month=month,
            total_rent_pln=total_rent,
            total_bills_pln=total_bills,
            total_due_pln=total_rent - total_bills,
        )

    def create_tenants_settlements(self, apartment_settlement: ApartmentSettlement) -> list[TenantSettlement]:
        """Rozliczenia najemców na podstawie rozliczenia mieszkania.

        Koszty (rachunki) dzielone są po równo między najemców mieszkania.
        Przelewy zostaną uwzględnione w kolejnym kroku, na razie wynoszą 0.
        Gdy mieszkanie nie ma najemców, zwracana jest pusta lista.
        """
        tenant_keys = [
            key for key, tenant in self.tenants.items()
            if tenant.apartment == apartment_settlement.apartment
        ]
        if not tenant_keys:
            return []

        bills_share = apartment_settlement.total_bills_pln / len(tenant_keys)
        rent = 0.0
        return [
            TenantSettlement(
                tenant=key,
                apartment_settlement=apartment_settlement.apartment,
                year=apartment_settlement.year,
                month=apartment_settlement.month,
                rent_pln=rent,
                bills_pln=bills_share,
                total_due_pln=bills_share,
                balance_pln=rent - bills_share,
            )
            for key in tenant_keys
        ]
