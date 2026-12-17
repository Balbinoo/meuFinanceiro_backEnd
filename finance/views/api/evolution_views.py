from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Sum
from django.db.models.functions import TruncDate,TruncMonth

from ...models import Income, Expense, AccountHistory

from decimal import Decimal

from django.utils import timezone

from finance.utils.date_utils import subtract_months

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getAllIncomeExpenses(request):
    transaction_type = request.query_params.get("transaction_type", "both")

    if transaction_type not in ["both", "income", "expense"]:
        return Response(
            {"error": "Invalid transaction_type. Use both, income or expense."},
            status=400
        )

    response_data = {
        "income": [],
        "expenses": [],
    }

    if transaction_type in ["both", "income"]:
        incomes = (
            Income.objects
            .filter(
                user=request.user,
                deleted_at__isnull=True
            )
            .annotate(transaction_date=TruncDate("date"))
            .values("transaction_date")
            .annotate(total=Sum("amount"))
            .order_by("transaction_date")
        )

        response_data["income"] = [
            [
                item["transaction_date"].isoformat(),
                float(item["total"])
            ]
            for item in incomes
        ]

    if transaction_type in ["both", "expense"]:
        expenses = (
            Expense.objects
            .filter(
                user=request.user,
                deleted_at__isnull=True
            )
            .annotate(transaction_date=TruncDate("date"))
            .values("transaction_date")
            .annotate(total=Sum("amount"))
            .order_by("transaction_date")
        )

        response_data["expenses"] = [
            [
                item["transaction_date"].isoformat(),
                float(item["total"])
            ]
            for item in expenses
        ]

    return Response(response_data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getAllExpensesByCategory(request):

    expenses = (
        Expense.objects
        .filter(
            user=request.user,
            deleted_at__isnull=True
        )
        .annotate(transaction_date=TruncDate("date"))
        .values("category", "transaction_date")
        .annotate(total=Sum("amount"))
        .order_by("category", "transaction_date")
    )

    expenses_by_category = {}

    for item in expenses:
        category = item["category"]

        if category not in expenses_by_category:
            expenses_by_category[category] = {
                "category": category,
                "data": []
            }

        expenses_by_category[category]["data"].append([
            item["transaction_date"].isoformat(),
            float(item["total"])
        ])

    return Response({
        "expenses_by_category": list(expenses_by_category.values())
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getAllNetGrowth(request):

    account_history = (
        AccountHistory.objects
        .filter(
            account__user=request.user,
            account__deleted_at__isnull=True,
#            deleted_at__isnull=True,
        )
        .values(
            "account_id",
            "account__name",
            "reference_date",
            "balance",
        )
        .order_by("account_id", "reference_date")
    )

    net_growth = {}

    for item in account_history:
        account_id = item["account_id"]

        if account_id not in net_growth:
            net_growth[account_id] = {
                "account_id": account_id,
                "account_name": item["account__name"],
                "data": [],
            }

        net_growth[account_id]["data"].append([
            item["reference_date"].isoformat(),
            float(item["balance"]),
        ])

    return Response({
        "net_growth": list(net_growth.values())
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getCalculateAverage(request):

    current_month = timezone.localdate().replace(day=1)
    start_date = subtract_months(current_month, 12)

    incomes = Income.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
        date__gte=start_date,
        date__lt=current_month,
    )

    expenses = Expense.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
        date__gte=start_date,
        date__lt=current_month,
    )

    total_income = (
        incomes.aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )

    total_expenses = (
        expenses.aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )

    # Conta os meses distintos com pelo menos uma movimentação.
    income_months = incomes.annotate(
        month=TruncMonth("date")
    ).values("month")

    expense_months = expenses.annotate(
        month=TruncMonth("date")
    ).values("month")

    months_with_data = set(
        income_months.values_list("month", flat=True)
    ) | set(
        expense_months.values_list("month", flat=True)
    )

    number_of_months = len(months_with_data)

    if number_of_months > 0:
        average_monthly_income = total_income / number_of_months
        average_monthly_expenses = total_expenses / number_of_months
        average_monthly_savings = (
            total_income - total_expenses
        ) / number_of_months
    else:
        average_monthly_income = Decimal("0.00")
        average_monthly_expenses = Decimal("0.00")
        average_monthly_savings = Decimal("0.00")

    saving_rate = (
        ((total_income - total_expenses) / total_income) * 100
        if total_income > 0
        else Decimal("0.00")
    )

    return Response({
        "average_monthly_income": round(average_monthly_income, 2),
        "average_monthly_expenses": round(average_monthly_expenses, 2),
        "average_monthly_savings": round(average_monthly_savings, 2),
        "saving_rate": round(saving_rate, 2),
        "months_count": number_of_months,
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getAverageSpendingByCategory(request):

    current_month = timezone.localdate().replace(day=1)
    start_date = subtract_months(current_month, 12)

    number_of_months = 12

    expenses_by_category = (
        Expense.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=start_date,
            date__lt=current_month,
        )
        .values("category")
        .annotate(total_spending=Sum("amount"))
        .order_by("-total_spending")
    )

    average_spending = []

    for item in expenses_by_category:
        average = item["total_spending"] / number_of_months

        average_spending.append({
            "category": item["category"],
            "average_spending": round(average, 2),
        })

    return Response({
        "average_spending_by_category": average_spending
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getAverageNetGrowthByAccount(request):
    account_history = (
        AccountHistory.objects
        .filter(
            account__user=request.user,
            account__deleted_at__isnull=True,
            deleted_at__isnull=True,
        )
        .values(
            "account_id",
            "account__name",
            "reference_date",
            "balance",
        )
        .order_by("account_id", "reference_date")
    )

    growth_by_account = {}

    for item in account_history:
        account_id = item["account_id"]

        if account_id not in growth_by_account:
            growth_by_account[account_id] = {
                "account_id": account_id,
                "account_name": item["account__name"],
                "previous_balance": None,
                "total_growth": Decimal("0.00"),
                "months_count": 0,
            }

        account = growth_by_account[account_id]
        current_balance = item["balance"]

        if account["previous_balance"] is not None:
            growth = current_balance - account["previous_balance"]

            account["total_growth"] += growth
            account["months_count"] += 1

        account["previous_balance"] = current_balance

    average_growth = []

    for account in growth_by_account.values():
        average = (
            account["total_growth"] / account["months_count"]
            if account["months_count"] > 0
            else Decimal("0.00")
        )

        average_growth.append({
            "account_name": account["account_name"],
            "average_growth": round(average, 2),
        })

    return Response({
        "average_net_growth_by_account": average_growth
    })
