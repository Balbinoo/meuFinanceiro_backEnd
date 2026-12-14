import pytest
from decimal import Decimal
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from finance.views.api.expense_views import subtract_months
from finance.models import Account, Expense, Income, Investment

User = get_user_model()

@pytest.mark.django_db
class TestExpectedMonthIncomes:

    def setup_method(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username="Testes",
            password="teste12345",
        )

        self.client.force_authenticate(user=self.user)

        self.account1 = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=10000,
        )

    def create_income(self, amount, income_date, deleted_at=None, user=None):
        return Income.objects.create(
            user=user or self.user,
            account=self.account1,
            amount=Decimal(str(amount)),
            date=income_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expected_month_incomes_authenticated(self):
        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 200
        assert response.data == {
            "expected_month_income": Decimal("0.00")
        }

    def test_should_calculate_average_of_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_income"] == Decimal("200.00")

    def test_should_ignore_incomes_outside_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)
        month_4 = subtract_months(current_month, 4)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)
        self.create_income(1000, month_4)

        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_income"] == Decimal("200.00")

    def test_should_ignore_deleted_incomes(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(
            300,
            month_3,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_income"] == Decimal("100.00")

    def test_should_ignore_incomes_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="outro.usuario@example.com",
        )

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        self.create_income(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_income"] == Decimal("200.00")

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/income_page/expected_incomes/"
        )

        assert response.status_code == 401

@pytest.mark.django_db
class TestExpectedFixedIncomes:

    def setup_method(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username="Testes",
            password="teste12345",
        )

        self.client.force_authenticate(user=self.user)

        self.account1 = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=10000,
        )

    def create_income(
        self,
        amount,
        income_date,
        income_type=Income.IncomeType.FIXED,
        user=None,
        deleted_at=None,
    ):
        user = user or self.user

        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                balance=10000,
            )

        return Income.objects.create(
            user=user,
            account=account,
            origin="Salário de teste",
            type=income_type,
            amount=Decimal(str(amount)),
            date=income_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expected_fixed_incomes_authenticated(self):
        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data == {
            "expected_fixed_income": Decimal("0.00")
        }

    def test_should_calculate_average_of_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data["expected_fixed_income"] == Decimal("200.00")

    def test_should_ignore_variable_incomes(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        # Receitas variáveis não devem entrar na média.
        self.create_income(
            1000,
            month_1,
            income_type=Income.IncomeType.VARIABLE,
        )

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data["expected_fixed_income"] == Decimal("200.00")

    def test_should_ignore_incomes_outside_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)
        month_4 = subtract_months(current_month, 4)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)
        self.create_income(1000, month_4)

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data["expected_fixed_income"] == Decimal("200.00")

    def test_should_ignore_deleted_incomes(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)

        self.create_income(
            300,
            month_3,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data["expected_fixed_income"] == Decimal("100.00")

    def test_should_ignore_incomes_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="outro.usuario@example.com",
        )

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        self.create_income(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 200

        assert response.data["expected_fixed_income"] == Decimal("200.00")

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/income_page/expected_fixed/"
        )

        assert response.status_code == 401

@pytest.mark.django_db
class TestExpectedVariableIncomes:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/expected_variable/"

    def create_income(
        self,
        amount,
        income_date,
        income_type=Income.IncomeType.VARIABLE,
        user=None,
        deleted_at=None
    ):
        user = user or self.user

        account = self.account

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                balance=Decimal("10000.00")
            )

        return Income.objects.create(
            user=user,
            account=account,
            origin="Receita de teste",
            type=income_type,
            amount=Decimal(str(amount)),
            date=income_date,
            deleted_at=deleted_at
        )

    def get_month_date(self, months_ago):
        today = timezone.localdate()
        current_month = today.replace(day=1)

        return subtract_months(current_month, months_ago)

    def test_expected_variable_income_without_records(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("0.00")

    def test_expected_variable_income_average_of_last_three_months(self):
        month_1 = self.get_month_date(1)
        month_2 = self.get_month_date(2)
        month_3 = self.get_month_date(3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("200.00")

    def test_ignores_fixed_incomes(self):
        month_1 = self.get_month_date(1)
        month_2 = self.get_month_date(2)
        month_3 = self.get_month_date(3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        self.create_income(
            1000,
            month_1,
            income_type=Income.IncomeType.FIXED
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("200.00")

    def test_ignores_incomes_outside_last_three_months(self):
        month_1 = self.get_month_date(1)
        month_2 = self.get_month_date(2)
        month_3 = self.get_month_date(3)
        month_4 = self.get_month_date(4)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)
        self.create_income(1000, month_4)

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("200.00")

    def test_ignores_deleted_incomes(self):
        month_1 = self.get_month_date(1)
        month_2 = self.get_month_date(2)
        month_3 = self.get_month_date(3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(
            300,
            month_3,
            deleted_at=timezone.now()
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("100.00")

    def test_ignores_incomes_from_other_users(self):
        month_1 = self.get_month_date(1)
        month_2 = self.get_month_date(2)
        month_3 = self.get_month_date(3)

        self.create_income(100, month_1)
        self.create_income(200, month_2)
        self.create_income(300, month_3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_income(
            9000,
            month_1,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["expected_variable_income"] == Decimal("200.00")

    def test_expected_variable_income_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401

@pytest.mark.django_db
class TestIncomeList:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/income_list/"

    def create_income(
        self,
        amount,
        income_date,
        income_type=Income.IncomeType.VARIABLE,
        user=None,
        deleted_at=None,
        account=None
    ):
        user = user or self.user
        account = account or self.account

        if user != self.user and account == self.account:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                balance=Decimal("10000.00")
            )

        return Income.objects.create(
            user=user,
            account=account,
            origin="Receita de teste",
            type=income_type,
            category="Other",
            amount=Decimal(str(amount)),
            date=income_date,
            deleted_at=deleted_at
        )

    def test_returns_all_user_incomes(self):
        self.create_income(100, date(2026, 1, 10))
        self.create_income(200, date(2026, 2, 15))
        self.create_income(300, date(2026, 3, 20))

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert len(response.data["income_list"]) == 3

    def test_returns_expected_income_fields(self):
        self.create_income(150, date(2026, 3, 10))

        response = self.client.get(self.url)

        assert response.status_code == 200

        income = response.data["income_list"][0]

        assert set(income.keys()) == {
            "origin",
            "type",
            "category",
            "date",
            "amount",
            "account_name"
        }

        assert income["origin"] == "Receita de teste"
        assert income["account_name"] == "Banco do Brasil"

    def test_orders_incomes_by_date_descending(self):
        self.create_income(100, date(2026, 1, 10))
        self.create_income(200, date(2026, 3, 10))
        self.create_income(300, date(2026, 2, 10))

        response = self.client.get(self.url)

        assert response.status_code == 200

        incomes = response.data["income_list"]

        assert [income["date"] for income in incomes] == [
            date(2026, 3, 10),
            date(2026, 2, 10),
            date(2026, 1, 10)
        ]

    def test_filters_incomes_by_period(self):
        self.create_income(100, date(2026, 1, 10))
        self.create_income(200, date(2026, 2, 15))
        self.create_income(300, date(2026, 2, 20))
        self.create_income(400, date(2026, 3, 10))

        response = self.client.get(
            self.url,
            {"period": "February 2026"}
        )

        assert response.status_code == 200

        incomes = response.data["income_list"]

        assert len(incomes) == 2
        assert all(
            income["date"].month == 2
            for income in incomes
        )

    def test_returns_empty_list_when_period_has_no_incomes(self):
        self.create_income(100, date(2026, 1, 10))

        response = self.client.get(
            self.url,
            {"period": "February 2026"}
        )

        assert response.status_code == 200
        assert response.data["income_list"] == []

    def test_returns_400_for_invalid_period(self):
        response = self.client.get(
            self.url,
            {"period": "2026-02"}
        )

        assert response.status_code == 400
        assert response.data == {
            "error": "Invalid period. Use Month YYYY."
        }

    def test_ignores_deleted_incomes(self):
        from django.utils import timezone

        self.create_income(100, date(2026, 1, 10))
        self.create_income(
            200,
            date(2026, 2, 10),
            deleted_at=timezone.now()
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert len(response.data["income_list"]) == 1
        assert response.data["income_list"][0]["amount"] == Decimal("100.00")

    def test_ignores_other_users_incomes(self):
        self.create_income(100, date(2026, 1, 10))

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_income(
            9000,
            date(2026, 1, 15),
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert len(response.data["income_list"]) == 1
        assert response.data["income_list"][0]["amount"] == Decimal("100.00")

    def test_filters_period_without_exposing_other_users_incomes(self):
        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_income(100, date(2026, 2, 10))

        self.create_income(
            9000,
            date(2026, 2, 15),
            user=other_user
        )

        response = self.client.get(
            self.url,
            {"period": "February 2026"}
        )

        assert response.status_code == 200
        assert len(response.data["income_list"]) == 1
        assert response.data["income_list"][0]["amount"] == Decimal("100.00")

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401


@pytest.mark.django_db
class TestInvestmentsList:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/investments_list/"

    def create_investment(
        self,
        name,
        investment_type,
        invested,
        user=None,
        account=None,
        deleted_at=None
    ):
        user = user or self.user

        if account is None:
            if user == self.user:
                account = self.account
            else:
                account = Account.objects.create(
                    user=user,
                    name="Outra conta",
                    balance=Decimal("10000.00")
                )

        return Investment.objects.create(
            account=account,
            name=name,
            type=investment_type,
            invested=Decimal(str(invested)),
            deleted_at=deleted_at
        )

    def test_returns_all_user_investments(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME,
            2000
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert len(response.data["investments_list"]) == 2

    def test_returns_expected_investment_fields(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1500
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investment = response.data["investments_list"][0]

        assert set(investment.keys()) == {
            "name",
            "type",
            "invested",
            "account_name"
        }

        assert investment["name"] == "CDB"
        assert investment["account_name"] == "Banco do Brasil"
        assert investment["invested"] == Decimal("1500.00")

    def test_orders_investments_by_created_at_descending(self):
        first = self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        second = self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME,
            2000
        )

        # Garante datas diferentes para não depender da precisão do banco.
        first.created_at = timezone.now() - timedelta(days=2)
        first.save(update_fields=["created_at"])

        second.created_at = timezone.now() - timedelta(days=1)
        second.save(update_fields=["created_at"])

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert investments[0]["name"] == "Ações"
        assert investments[1]["name"] == "CDB"

    def test_filters_investments_by_account(self):
        another_account = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        self.create_investment(
            "CDB Banco do Brasil",
            Investment.InvestmentType.FIXED_INCOME,
            1000,
            account=self.account
        )

        self.create_investment(
            "Tesouro Direto",
            Investment.InvestmentType.FIXED_INCOME,
            2000,
            account=another_account
        )

        response = self.client.get(
            self.url,
            {"account": "Nubank"}
        )

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert len(investments) == 1
        assert investments[0]["name"] == "Tesouro Direto"
        assert investments[0]["account_name"] == "Nubank"

    def test_filters_investments_by_type(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME,
            2000
        )

        response = self.client.get(
            self.url,
            {"type": Investment.InvestmentType.FIXED_INCOME}
        )

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert len(investments) == 1
        assert investments[0]["name"] == "CDB"
        assert investments[0]["type"] == Investment.InvestmentType.FIXED_INCOME

    def test_filters_investments_by_account_and_type(self):
        another_account = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        self.create_investment(
            "CDB Banco do Brasil",
            Investment.InvestmentType.FIXED_INCOME,
            1000,
            account=self.account
        )

        self.create_investment(
            "Ações Banco do Brasil",
            Investment.InvestmentType.VARIABLE_INCOME,
            2000,
            account=self.account
        )

        self.create_investment(
            "CDB Nubank",
            Investment.InvestmentType.FIXED_INCOME,
            3000,
            account=another_account
        )

        response = self.client.get(
            self.url,
            {
                "account": "Banco do Brasil",
                "type": Investment.InvestmentType.FIXED_INCOME
            }
        )

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert len(investments) == 1
        assert investments[0]["name"] == "CDB Banco do Brasil"

    def test_returns_empty_list_when_account_does_not_exist(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        response = self.client.get(
            self.url,
            {"account": "Conta inexistente"}
        )

        assert response.status_code == 200
        assert response.data["investments_list"] == []

    def test_returns_empty_list_when_type_does_not_exist(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        response = self.client.get(
            self.url,
            {"type": "Tipo inexistente"}
        )

        assert response.status_code == 200
        assert response.data["investments_list"] == []

    def test_ignores_deleted_investments(self):
        from django.utils import timezone

        self.create_investment(
            "CDB ativo",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        self.create_investment(
            "CDB removido",
            Investment.InvestmentType.FIXED_INCOME,
            2000,
            deleted_at=timezone.now()
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert len(investments) == 1
        assert investments[0]["name"] == "CDB ativo"

    def test_ignores_other_users_investments(self):
        self.create_investment(
            "Meu CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_investment(
            "CDB de outro usuário",
            Investment.InvestmentType.FIXED_INCOME,
            9000,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list"]

        assert len(investments) == 1
        assert investments[0]["name"] == "Meu CDB"

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401


@pytest.mark.django_db
class TestAllInvestmentTypes:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/investment_types/"

    def create_investment(
        self,
        name,
        investment_type,
        user=None,
        deleted_at=None
    ):
        user = user or self.user
        account = self.account

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                balance=Decimal("10000.00")
            )

        return Investment.objects.create(
            account=account,
            name=name,
            type=investment_type,
            invested=Decimal("1000.00"),
            deleted_at=deleted_at
        )

    def test_returns_all_distinct_investment_types(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME
        )

        self.create_investment(
            "Tesouro Direto",
            Investment.InvestmentType.FIXED_INCOME
        )

        self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investment_types = response.data["investment_type_list"]

        assert len(investment_types) == 2
        assert set(investment_types) == {
            Investment.InvestmentType.FIXED_INCOME,
            Investment.InvestmentType.VARIABLE_INCOME
        }

    def test_returns_empty_list_when_user_has_no_investments(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["investment_type_list"] == []

    def test_ignores_deleted_investments(self):
        self.create_investment(
            "CDB ativo",
            Investment.InvestmentType.FIXED_INCOME
        )

        self.create_investment(
            "Ações removidas",
            Investment.InvestmentType.VARIABLE_INCOME,
            deleted_at=timezone.now()
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investment_types = response.data["investment_type_list"]

        assert investment_types == [
            Investment.InvestmentType.FIXED_INCOME
        ]

    def test_ignores_other_users_investment_types(self):
        self.create_investment(
            "Meu CDB",
            Investment.InvestmentType.FIXED_INCOME
        )

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_investment(
            "Ações de outro usuário",
            Investment.InvestmentType.VARIABLE_INCOME,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investment_types = response.data["investment_type_list"]

        assert investment_types == [
            Investment.InvestmentType.FIXED_INCOME
        ]

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401


@pytest.mark.django_db
class TestTotalInvested:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/total_invested/"

    def create_investment(
        self,
        name,
        invested,
        user=None,
        deleted_at=None,
        account=None
    ):
        user = user or self.user

        if account is None:
            if user == self.user:
                account = self.account
            else:
                account = Account.objects.create(
                    user=user,
                    name="Outra conta",
                    balance=Decimal("10000.00")
                )

        return Investment.objects.create(
            account=account,
            name=name,
            type=Investment.InvestmentType.FIXED_INCOME,
            invested=Decimal(str(invested)),
            deleted_at=deleted_at
        )

    def test_returns_total_invested(self):
        self.create_investment("CDB", 1000)
        self.create_investment("Tesouro Direto", 2000)
        self.create_investment("Ações", 3000)

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total_invested"] == Decimal("6000.00")

    def test_returns_zero_when_user_has_no_investments(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total_invested"] == 0

    def test_ignores_deleted_investments(self):
        self.create_investment("CDB ativo", 1000)

        self.create_investment(
            "Tesouro removido",
            2000,
            deleted_at=timezone.now()
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total_invested"] == Decimal("1000.00")

    def test_ignores_other_users_investments(self):
        self.create_investment("Meu CDB", 1000)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_investment(
            "CDB de outro usuário",
            9000,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total_invested"] == Decimal("1000.00")

    def test_sums_investments_from_different_accounts(self):
        another_account = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        self.create_investment(
            "CDB Banco do Brasil",
            1000,
            account=self.account
        )

        self.create_investment(
            "Tesouro Direto Nubank",
            2000,
            account=another_account
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total_invested"] == Decimal("3000.00")

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401

@pytest.mark.django_db
class TestInvestmentsListByType:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/investments_list_by_type/"

    def create_investment(
        self,
        name,
        investment_type,
        invested,
        user=None,
        account=None,
        deleted_at=None
    ):
        user = user or self.user

        if account is None:
            if user == self.user:
                account = self.account
            else:
                account = Account.objects.create(
                    user=user,
                    name="Outra conta",
                    balance=Decimal("10000.00")
                )

        return Investment.objects.create(
            account=account,
            name=name,
            type=investment_type,
            invested=Decimal(str(invested)),
            deleted_at=deleted_at
        )

    def test_groups_investments_by_type(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        self.create_investment(
            "Tesouro Direto",
            Investment.InvestmentType.FIXED_INCOME,
            2000
        )

        self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME,
            3000
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_type"]

        assert len(investments) == 2

        fixed_income = next(
            item for item in investments
            if item["type"] == Investment.InvestmentType.FIXED_INCOME
        )

        variable_income = next(
            item for item in investments
            if item["type"] == Investment.InvestmentType.VARIABLE_INCOME
        )

        assert fixed_income["invested"] == Decimal("3000.00")
        assert variable_income["invested"] == Decimal("3000.00")

    def test_orders_types_by_total_invested_descending(self):
        self.create_investment(
            "CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        self.create_investment(
            "Ações",
            Investment.InvestmentType.VARIABLE_INCOME,
            5000
        )

        self.create_investment(
            "Fundos",
            Investment.InvestmentType.FUNDS,
            3000
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_type"]

        assert [
            item["type"] for item in investments
        ] == [
            Investment.InvestmentType.VARIABLE_INCOME,
            Investment.InvestmentType.FUNDS,
            Investment.InvestmentType.FIXED_INCOME
        ]

        assert [
            item["invested"] for item in investments
        ] == [
            Decimal("5000.00"),
            Decimal("3000.00"),
            Decimal("1000.00")
        ]

    def test_returns_empty_list_without_investments(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["investments_list_by_type"] == []

    def test_ignores_other_users_investments(self):
        self.create_investment(
            "Meu CDB",
            Investment.InvestmentType.FIXED_INCOME,
            1000
        )

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_investment(
            "CDB de outro usuário",
            Investment.InvestmentType.FIXED_INCOME,
            9000,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_type"]

        assert len(investments) == 1
        assert investments[0]["invested"] == Decimal("1000.00")

    def test_sums_investments_from_different_accounts(self):
        another_account = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        self.create_investment(
            "CDB Banco do Brasil",
            Investment.InvestmentType.FIXED_INCOME,
            1000,
            account=self.account
        )

        self.create_investment(
            "Tesouro Direto Nubank",
            Investment.InvestmentType.FIXED_INCOME,
            2000,
            account=another_account
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_type"]

        assert len(investments) == 1
        assert investments[0]["type"] == Investment.InvestmentType.FIXED_INCOME
        assert investments[0]["invested"] == Decimal("3000.00")

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401

@pytest.mark.django_db
class TestInvestmentsListByAccount:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/investments_list_by_account/"

    def create_investment(
        self,
        name,
        invested,
        account=None,
        user=None,
        deleted_at=None
    ):
        user = user or self.user

        if account is None:
            if user == self.user:
                account = self.account
            else:
                account = Account.objects.create(
                    user=user,
                    name="Outra conta",
                    balance=Decimal("10000.00")
                )

        return Investment.objects.create(
            account=account,
            name=name,
            type=Investment.InvestmentType.FIXED_INCOME,
            invested=Decimal(str(invested)),
            deleted_at=deleted_at
        )

    def test_groups_investments_by_account(self):
        another_account = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        self.create_investment("CDB", 1000, account=self.account)
        self.create_investment("Tesouro Direto", 2000, account=self.account)
        self.create_investment("CDB Nubank", 3000, account=another_account)

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_account"]

        assert len(investments) == 2

        investments_by_account = {
            item["account_name"]: item["invested"]
            for item in investments
        }

        assert investments_by_account == {
            "Banco do Brasil": Decimal("3000.00"),
            "Nubank": Decimal("3000.00")
        }

    def test_orders_accounts_by_total_invested_descending(self):
        account_1 = self.account

        account_2 = Account.objects.create(
            user=self.user,
            name="Nubank",
            balance=Decimal("5000.00")
        )

        account_3 = Account.objects.create(
            user=self.user,
            name="Inter",
            balance=Decimal("3000.00")
        )

        self.create_investment("CDB", 1000, account=account_1)
        self.create_investment("CDB Nubank", 5000, account=account_2)
        self.create_investment("CDB Inter", 3000, account=account_3)

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_account"]

        assert [
            item["account_name"] for item in investments
        ] == [
            "Nubank",
            "Inter",
            "Banco do Brasil"
        ]

        assert [
            item["invested"] for item in investments
        ] == [
            Decimal("5000.00"),
            Decimal("3000.00"),
            Decimal("1000.00")
        ]

    def test_returns_empty_list_without_investments(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["investments_list_by_account"] == []

    def test_ignores_other_users_investments(self):
        self.create_investment("Meu CDB", 1000)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_investment(
            "CDB de outro usuário",
            9000,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200

        investments = response.data["investments_list_by_account"]

        assert len(investments) == 1
        assert investments[0]["account_name"] == "Banco do Brasil"
        assert investments[0]["invested"] == Decimal("1000.00")

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401

@pytest.mark.django_db
class TestMonthTotalFixedVariable:

    def setup_method(self):
        self.user = User.objects.create_user(
            username="Testes",
            email="testes@email.com",
            password="teste123"
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            balance=Decimal("10000.00")
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = "/api/income_page/income_total_fixed_variable/"

    def create_income(
        self,
        amount,
        income_type,
        income_date=None,
        user=None,
        deleted_at=None
    ):
        user = user or self.user
        account = self.account

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                balance=Decimal("10000.00")
            )

        return Income.objects.create(
            user=user,
            account=account,
            origin="Receita de teste",
            type=income_type,
            category="Other",
            amount=Decimal(str(amount)),
            date=income_date or timezone.localdate(),
            deleted_at=deleted_at
        )

    def test_returns_zero_when_user_has_no_incomes(self):
        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data == {
            "total": 0,
            "fixed": 0,
            "variable": 0
        }

    def test_returns_total_fixed_and_variable_incomes(self):
        today = timezone.localdate()

        self.create_income(
            3000,
            Income.IncomeType.FIXED,
            today
        )

        self.create_income(
            1000,
            Income.IncomeType.VARIABLE,
            today
        )

        self.create_income(
            500,
            Income.IncomeType.VARIABLE,
            today
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total"] == Decimal("4500.00")
        assert response.data["fixed"] == Decimal("3000.00")
        assert response.data["variable"] == Decimal("1500.00")

    def test_returns_only_fixed_income(self):
        self.create_income(
            3000,
            Income.IncomeType.FIXED
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total"] == Decimal("3000.00")
        assert response.data["fixed"] == Decimal("3000.00")
        assert response.data["variable"] == 0

    def test_returns_only_variable_income(self):
        self.create_income(
            1500,
            Income.IncomeType.VARIABLE
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total"] == Decimal("1500.00")
        assert response.data["fixed"] == 0
        assert response.data["variable"] == Decimal("1500.00")

    def test_ignores_incomes_from_previous_month(self):
        today = timezone.localdate()

        previous_month = (
            today.replace(day=1) - timedelta(days=1)
        )

        self.create_income(
            3000,
            Income.IncomeType.FIXED,
            previous_month
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data == {
            "total": 0,
            "fixed": 0,
            "variable": 0
        }

    def test_ignores_incomes_from_next_month(self):
        today = timezone.localdate()

        if today.month == 12:
            next_month = today.replace(
                year=today.year + 1,
                month=1,
                day=1
            )
        else:
            next_month = today.replace(
                month=today.month + 1,
                day=1
            )

        self.create_income(
            2000,
            Income.IncomeType.VARIABLE,
            next_month
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data == {
            "total": 0,
            "fixed": 0,
            "variable": 0
        }

    def test_ignores_other_users_incomes(self):
        self.create_income(
            3000,
            Income.IncomeType.FIXED
        )

        other_user = User.objects.create_user(
            username="OutroUsuario",
            email="outro@email.com",
            password="teste123"
        )

        self.create_income(
            9000,
            Income.IncomeType.VARIABLE,
            user=other_user
        )

        response = self.client.get(self.url)

        assert response.status_code == 200
        assert response.data["total"] == Decimal("3000.00")
        assert response.data["fixed"] == Decimal("3000.00")
        assert response.data["variable"] == 0

    def test_requires_authentication(self):
        client = APIClient()

        response = client.get(self.url)

        assert response.status_code == 401
