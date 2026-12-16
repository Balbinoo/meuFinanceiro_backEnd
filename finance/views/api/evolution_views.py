
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Sum
from django.db.models.functions import TruncDate

from ...models import Income, Expense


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
