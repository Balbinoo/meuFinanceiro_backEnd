from datetime import date
from decimal import Decimal

import datetime
from datetime import datetime

from django.db.models.functions import TruncMonth
from django.db.models import Sum,F
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from finance.models import Expense

from datetime import date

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

def subtract_months(date_value, months):
    month = date_value.month - months
    year = date_value.year

    while month <= 0:
        month += 12
        year -= 1

    while month > 12:
        month -= 12
        year += 1

    return date(year, month, 1)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expensesByCategory(request):

    current_month = timezone.localdate().replace(day=1)

    first_month = subtract_months(current_month, 4)

    # Consulta agrupada por categoria, ano e mês
    expenses = Expense.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
        date__gte=first_month,
        date__lt=subtract_months(current_month, -1),
    ).values(
        "category",
        "date__year",
        "date__month",
    ).annotate(
        total=Sum("amount")
    )

    # Criar os últimos 5 meses dinamicamente
    months = []

    for i in range(5):
        month_date = subtract_months(current_month, i)

        months.append({
            "key": month_date.strftime("%Y-%m"),
            "label": month_date.strftime("%B").capitalize(),
        })

    # Inicializar todas as categorias com valores zerados
    result = {
        category: {
            month["key"]: Decimal("0.00")
            for month in months
        }
        for category in Expense.Category.values
    }

    # Inserir os totais encontrados
    for expense in expenses:
        month_key = (
            f'{expense["date__year"]}-'
            f'{expense["date__month"]:02d}'
        )

        result[expense["category"]][month_key] = expense["total"]

    return Response({
        "months": months,
        "expenses": {
            category: {
                month: float(total)
                for month, total in values.items()
            }
            for category, values in result.items()
        }
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def variableExpenses(request):
    current_month = timezone.localdate().replace(day=1)

    # Primeiro mês do intervalo: mês atual - 4 meses
    first_month = subtract_months(current_month, 3)

    expenses = (
        Expense.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            type=Expense.ExpenseType.VARIABLE,
            date__gte=first_month,
            date__lt=subtract_months(current_month, -1),
        )
        .annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )

    # Inicializa os cinco meses com zero
    monthly_totals = {}

    for i in range(4):
        month = subtract_months(current_month, 3 - i)
        key = month.strftime("%Y-%m")

        monthly_totals[key] = {
            "month": month.strftime("%b"),
            "year": month.year,
            "total": 0,
        }

    # Preenche os valores encontrados no banco
    for expense in expenses:
        key = expense["month"].strftime("%Y-%m")

        if key in monthly_totals:
            monthly_totals[key]["total"] = float(expense["total"])

    return Response({
        "months": list(monthly_totals.values())
    })