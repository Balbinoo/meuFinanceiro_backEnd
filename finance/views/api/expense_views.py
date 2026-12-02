from datetime import date
from decimal import Decimal

import datetime
from datetime import datetime

from django.db.models import Sum,F
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from finance.models import Expense


def subtract_months(date_value, months):
    month = date_value.month - months
    year = date_value.year

    while month <= 0:
        month += 12
        year -= 1

    return date(year, month, 1)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedMonthExpenses(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Expense.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=month_start,
            date__lt=month_end,
        ).aggregate(
            total=Sum("amount")
        )["total"]

        # Se não houver despesas no mês, considera zero.
        total = total if total is not None else Decimal("0.00")

        monthly_totals.append({
            "month": month_start.strftime("%m/%Y"),
            "total": total,
        })

    # Média aritmética dos três totais mensais.
    expected_total = sum(
        (item["total"] for item in monthly_totals),
        Decimal("0.00")
    ) / Decimal("3")

    expected_total = expected_total.quantize(Decimal("0.01"))

    return Response({
        "expected_month_expense": expected_total,
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedFixedExpenses(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Expense.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=month_start,
            date__lt=month_end,
            type=Expense.ExpenseType.FIXED
        ).aggregate(
            total=Sum("amount")
        )["total"]
        
        # Se não houver despesas no mês, considera zero.
        total = total if total is not None else Decimal("0.00")

        monthly_totals.append({
            "month": month_start.strftime("%m/%Y"),
            "total": total,
        })

    # Média aritmética dos três totais mensais.
    expected_total = sum(
        (item["total"] for item in monthly_totals),
        Decimal("0.00")
    ) / Decimal("3")

    expected_total = expected_total.quantize(Decimal("0.01"))

    return Response({
        "expected_fixed_expense": expected_total,
    })



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedVariableExpenses(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Expense.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=month_start,
            date__lt=month_end,
            type=Expense.ExpenseType.VARIABLE
        ).aggregate(
            total=Sum("amount")
        )["total"]
        
        # Se não houver despesas no mês, considera zero.
        total = total if total is not None else Decimal("0.00")

        monthly_totals.append({
            "month": month_start.strftime("%m/%Y"),
            "total": total,
        })

    # Média aritmética dos três totais mensais.
    expected_total = sum(
        (item["total"] for item in monthly_totals),
        Decimal("0.00")
    ) / Decimal("3")

    expected_total = expected_total.quantize(Decimal("0.01"))

    return Response({
        "expected_variable_expense": expected_total,
    })

from datetime import datetime

from django.db.models import F

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from finance.models import Expense


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def fixedExpenses(request):

    period = request.query_params.get("period")

    expenses = Expense.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
        type=Expense.ExpenseType.FIXED,
    )

    if period:

        try:
            selected_date = datetime.strptime(period, "%B %Y")

            expenses = expenses.filter(
                date__year=selected_date.year,
                date__month=selected_date.month,
            )

        except ValueError:
            return Response(
                {"error": "Invalid period. Use Month YYYY."},
                status=400,
            )

    expenses = expenses.values(
        "store",
        "name",
        "category",
        "type",
        "date",
        "amount",
        account_name=F("account__name"),
    ).order_by("-date")

    return Response({
        "fixed_expenses": list(expenses)
    })