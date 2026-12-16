from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Sum
from django.db.models.functions import TruncDate

from ...models import Income, Expense, AccountHistory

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