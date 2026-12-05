

import pytest
from decimal import Decimal
from datetime import date
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from finance.views.api.expense_views import subtract_months
from finance.models import Account, Expense

User = get_user_model()

@pytest.mark.django_db
class TestExpectedMonthExpenses:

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
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        user=None,
        deleted_at=None,
    ):
        user = user or self.user

        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name="Despesa de teste",
            category="Food",
            type="Variable",
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expected_month_expenses_authenticated(self):
        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 200
        assert response.data == {
            "expected_month_expense": Decimal("0.00")
        }

    def test_should_calculate_average_of_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_expense"] == Decimal("200.00")

    def test_should_ignore_expenses_outside_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)
        month_4 = subtract_months(current_month, 4)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)
        self.create_expense(1000, month_4)

        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_expense"] == Decimal("200.00")

    def test_should_ignore_deleted_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(
            300,
            month_3,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_expense"] == Decimal("100.00")

    def test_should_ignore_expenses_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="outro.usuario@example.com",
        )

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        self.create_expense(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 200
        assert response.data["expected_month_expense"] == Decimal("200.00")

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/expected_expenses/"
        )

        assert response.status_code == 401

@pytest.mark.django_db
class TestExpectedFixedExpenses:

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
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        expense_type=Expense.ExpenseType.FIXED,
        user=None,
        deleted_at=None,
    ):
        user = user or self.user
        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name="Despesa de teste",
            category="Housing",
            type=expense_type,
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expected_fixed_expenses_authenticated(self):
        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data == {
            "expected_fixed_expense": Decimal("0.00")
        }

    def test_should_calculate_average_of_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data["expected_fixed_expense"] == Decimal("200.00")

    def test_should_ignore_variable_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        # Despesas variáveis não devem entrar na média.
        self.create_expense(
            1000,
            month_1,
            expense_type=Expense.ExpenseType.VARIABLE,
        )

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data["expected_fixed_expense"] == Decimal("200.00")

    def test_should_ignore_expenses_outside_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)
        month_4 = subtract_months(current_month, 4)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)
        self.create_expense(1000, month_4)

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data["expected_fixed_expense"] == Decimal("200.00")

    def test_should_ignore_deleted_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(
            300,
            month_3,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data["expected_fixed_expense"] == Decimal("100.00")

    def test_should_ignore_expenses_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="teste@email.com",
        )

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        self.create_expense(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 200
        assert response.data["expected_fixed_expense"] == Decimal("200.00")

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/expected_fixed/"
        )

        assert response.status_code == 401

@pytest.mark.django_db
class TestExpectedVariableExpenses:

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
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        expense_type=Expense.ExpenseType.VARIABLE,
        user=None,
        deleted_at=None,
    ):
        user = user or self.user
        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name="Despesa de teste",
            category="Housing",
            type=expense_type,
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expected_variable_expenses_authenticated(self):
        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data == {
            "expected_variable_expense": Decimal("0.00")
        }

    def test_should_calculate_average_of_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data["expected_variable_expense"] == Decimal("200.00")

    def test_should_ignore_fixed_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        # Despesas variáveis não devem entrar na média.
        self.create_expense(
            1000,
            month_1,
            expense_type=Expense.ExpenseType.FIXED,
        )

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data["expected_variable_expense"] == Decimal("200.00")

    def test_should_ignore_expenses_outside_last_three_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)
        month_4 = subtract_months(current_month, 4)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)
        self.create_expense(1000, month_4)

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data["expected_variable_expense"] == Decimal("200.00")

    def test_should_ignore_deleted_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(
            300,
            month_3,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data["expected_variable_expense"] == Decimal("100.00")

    def test_should_ignore_expenses_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)
        month_3 = subtract_months(current_month, 3)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="teste@email.com",
        )

        self.create_expense(100, month_1)
        self.create_expense(200, month_2)
        self.create_expense(300, month_3)

        self.create_expense(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 200
        assert response.data["expected_variable_expense"] == Decimal("200.00")

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/expected_variable/"
        )

        assert response.status_code == 401

@pytest.mark.django_db
class TestFixedExpenses:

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
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        expense_type=Expense.ExpenseType.FIXED,
        user=None,
        deleted_at=None,
        name="Despesa de teste",
        store="Mercado",
        category="Housing",
    ):
        user = user or self.user
        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name=name,
            store=store,
            category=category,
            type=expense_type,
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_fixed_expenses_authenticated(self):
        self.create_expense(100, date(2026, 1, 10))
        self.create_expense(200, date(2026, 1, 15))

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert len(response.data["fixed_expenses"]) == 2

    def test_should_return_empty_list_when_there_are_no_expenses(self):
        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert response.data["fixed_expenses"] == []

    def test_should_filter_expenses_by_period(self):
        self.create_expense(100, date(2026, 1, 10))
        self.create_expense(200, date(2026, 1, 20))
        self.create_expense(300, date(2026, 2, 10))

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/",
            {"period": "January 2026"},
        )

        assert response.status_code == 200
        assert len(response.data["fixed_expenses"]) == 2

        amounts = [
            expense["amount"]
            for expense in response.data["fixed_expenses"]
        ]

        assert amounts == [Decimal("200.00"), Decimal("100.00")]

    def test_should_return_empty_list_when_period_has_no_expenses(self):
        self.create_expense(100, date(2026, 1, 10))

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/",
            {"period": "February 2026"},
        )

        assert response.status_code == 200
        assert response.data["fixed_expenses"] == []

    def test_should_return_400_when_period_is_invalid(self):
        response = self.client.get(
            "/api/expenses_page/fixed_expenses/",
            {"period": "Invalid Period"},
        )

        assert response.status_code == 400
        assert response.data == {
            "error": "Invalid period. Use Month YYYY."
        }

    def test_should_ignore_variable_expenses(self):
        self.create_expense(100, date(2026, 1, 10))

        self.create_expense(
            200,
            date(2026, 1, 15),
            expense_type=Expense.ExpenseType.VARIABLE,
        )

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert len(response.data["fixed_expenses"]) == 1
        assert response.data["fixed_expenses"][0]["amount"] == Decimal("100.00")

    def test_should_ignore_deleted_expenses(self):
        self.create_expense(100, date(2026, 1, 10))

        self.create_expense(
            200,
            date(2026, 1, 15),
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert len(response.data["fixed_expenses"]) == 1

    def test_should_ignore_expenses_from_other_users(self):
        self.create_expense(100, date(2026, 1, 10))

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="teste@email.com",
        )

        self.create_expense(
            9000,
            date(2026, 1, 15),
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert len(response.data["fixed_expenses"]) == 1
        assert response.data["fixed_expenses"][0]["amount"] == Decimal("100.00")

    def test_should_return_expenses_ordered_by_date_descending(self):
        self.create_expense(100, date(2026, 1, 10))
        self.create_expense(200, date(2026, 1, 20))
        self.create_expense(300, date(2026, 1, 15))

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200

        dates = [
            expense["date"]
            for expense in response.data["fixed_expenses"]
        ]

        assert dates == [
            date(2026, 1, 20),
            date(2026, 1, 15),
            date(2026, 1, 10),
        ]

    def test_should_return_account_name(self):
        self.create_expense(100, date(2026, 1, 10))

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 200
        assert response.data["fixed_expenses"][0]["account_name"] == "Banco do Brasil"

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/fixed_expenses/"
        )

        assert response.status_code == 401


#-------------


@pytest.mark.django_db
class TestExpensesByCategory:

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
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        category="Food",
        user=None,
        deleted_at=None,
    ):
        user = user or self.user
        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name="Despesa de teste",
            store="Mercado",
            category=category,
            type=Expense.ExpenseType.VARIABLE,
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_expenses_by_category_authenticated(self):
        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200
        assert "months" in response.data
        assert "expenses" in response.data

    def test_should_return_last_five_months(self):
        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        current_month = timezone.localdate().replace(day=1)

        expected_months = []

        for i in range(5):
            month_date = subtract_months(current_month, i)

            expected_months.append({
                "key": month_date.strftime("%Y-%m"),
                "label": month_date.strftime("%B").capitalize(),
            })

        assert response.status_code == 200
        assert response.data["months"] == expected_months

    def test_should_initialize_all_categories_with_zero(self):
        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200

        for category in Expense.Category.values:
            assert category in response.data["expenses"]

            for month in response.data["months"]:
                assert response.data["expenses"][category][month["key"]] == 0.0

    def test_should_calculate_expenses_by_category_and_month(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)

        self.create_expense(
            100,
            month_1,
            category=Expense.Category.FOOD,
        )

        self.create_expense(
            200,
            month_1,
            category=Expense.Category.FOOD,
        )

        self.create_expense(
            300,
            month_2,
            category=Expense.Category.TRANSPORT,
        )

        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200

        food = response.data["expenses"][Expense.Category.FOOD]
        transport = response.data["expenses"][Expense.Category.TRANSPORT]

        assert food[month_1.strftime("%Y-%m")] == 300.0
        assert food[month_2.strftime("%Y-%m")] == 0.0

        assert transport[month_1.strftime("%Y-%m")] == 0.0
        assert transport[month_2.strftime("%Y-%m")] == 300.0

    def test_should_ignore_expenses_outside_last_five_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_5 = subtract_months(current_month, 5)

        self.create_expense(
            1000,
            month_5,
            category=Expense.Category.FOOD,
        )

        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200

        food = response.data["expenses"][Expense.Category.FOOD]

        assert all(value == 0.0 for value in food.values())

    def test_should_ignore_deleted_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(
            100,
            month_1,
            category=Expense.Category.FOOD,
        )

        self.create_expense(
            500,
            month_1,
            category=Expense.Category.FOOD,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200

        food = response.data["expenses"][Expense.Category.FOOD]

        assert food[month_1.strftime("%Y-%m")] == 100.0

    def test_should_ignore_expenses_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(
            100,
            month_1,
            category=Expense.Category.FOOD,
        )

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="teste@email.com",
        )

        self.create_expense(
            9000,
            month_1,
            category=Expense.Category.FOOD,
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 200

        food = response.data["expenses"][Expense.Category.FOOD]

        assert food[month_1.strftime("%Y-%m")] == 100.0

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/expenses_by_category/"
        )

        assert response.status_code == 401



#----------------------


@pytest.mark.django_db
class TestVariableExpenses:

    def setup_method(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username="Testes",
            password="teste12345",
            email="teste@email.com"
        )

        self.client.force_authenticate(user=self.user)

        self.account1 = Account.objects.create(
            user=self.user,
            name="Banco do Brasil",
            type="Banco",
            balance=10000,
        )

    def create_expense(
        self,
        amount,
        expense_date,
        expense_type=Expense.ExpenseType.VARIABLE,
        user=None,
        deleted_at=None,
    ):
        user = user or self.user
        account = self.account1

        if user != self.user:
            account = Account.objects.create(
                user=user,
                name="Outra conta",
                type="Banco",
                balance=10000,
            )

        return Expense.objects.create(
            user=user,
            account=account,
            name="Despesa de teste",
            store="Mercado",
            category="Food",
            type=expense_type,
            amount=Decimal(str(amount)),
            date=expense_date,
            deleted_at=deleted_at,
        )

    def test_should_return_variable_expenses_authenticated(self):
        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200
        assert "months" in response.data

    def test_should_return_last_four_months(self):
        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        current_month = timezone.localdate().replace(day=1)

        expected_months = []

        for i in range(4):
            month = subtract_months(current_month, 3 - i)

            expected_months.append({
                "month": month.strftime("%b"),
                "year": month.year,
                "total": 0,
            })

        assert response.status_code == 200
        assert response.data["months"] == expected_months

    def test_should_calculate_monthly_variable_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)
        month_2 = subtract_months(current_month, 2)

        self.create_expense(100, month_1)
        self.create_expense(200, month_1)
        self.create_expense(300, month_2)

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        months = response.data["months"]

        month_1_result = next(
            item for item in months
            if item["year"] == month_1.year
            and item["month"] == month_1.strftime("%b")
        )

        month_2_result = next(
            item for item in months
            if item["year"] == month_2.year
            and item["month"] == month_2.strftime("%b")
        )

        assert month_1_result["total"] == 300.0
        assert month_2_result["total"] == 300.0

    def test_should_initialize_months_without_expenses_with_zero(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(150, month_1)

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        months = response.data["months"]

        for item in months:
            if (
                item["year"] == month_1.year
                and item["month"] == month_1.strftime("%b")
            ):
                assert item["total"] == 150.0
            else:
                assert item["total"] == 0

    def test_should_ignore_fixed_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(100, month_1)

        self.create_expense(
            500,
            month_1,
            expense_type=Expense.ExpenseType.FIXED,
        )

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        result = next(
            item for item in response.data["months"]
            if item["year"] == month_1.year
            and item["month"] == month_1.strftime("%b")
        )

        assert result["total"] == 100.0

    def test_should_ignore_expenses_outside_last_four_months(self):
        current_month = timezone.localdate().replace(day=1)

        month_4 = subtract_months(current_month, 4)

        self.create_expense(1000, month_4)

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        assert all(
            item["total"] == 0
            for item in response.data["months"]
        )

    def test_should_ignore_deleted_expenses(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(100, month_1)

        self.create_expense(
            500,
            month_1,
            deleted_at=timezone.now(),
        )

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        result = next(
            item for item in response.data["months"]
            if item["year"] == month_1.year
            and item["month"] == month_1.strftime("%b")
        )

        assert result["total"] == 100.0

    def test_should_ignore_expenses_from_other_users(self):
        current_month = timezone.localdate().replace(day=1)

        month_1 = subtract_months(current_month, 1)

        self.create_expense(100, month_1)

        other_user = User.objects.create_user(
            username="OutroUsuario",
            password="teste12345",
            email="outro.usuario@example.com",
        )

        self.create_expense(
            9000,
            month_1,
            user=other_user,
        )

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 200

        result = next(
            item for item in response.data["months"]
            if item["year"] == month_1.year
            and item["month"] == month_1.strftime("%b")
        )

        assert result["total"] == 100.0

    def test_should_return_401_when_user_is_not_authenticated(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/expenses_page/variable_expenses/"
        )

        assert response.status_code == 401
