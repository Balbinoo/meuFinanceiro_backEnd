from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Sum,F
from django.utils import timezone

from datetime import date, datetime
from decimal import Decimal

from finance.utils.date_utils import subtract_months
from finance.models import Income

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedMonthIncomes(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Income.objects.filter(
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
        "expected_month_income": expected_total,
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedFixedIncomes(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Income.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=month_start,
            date__lt=month_end,
            type=Income.IncomeType.FIXED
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
        "expected_fixed_income": expected_total,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def expectedVariableIncomes(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    monthly_totals = []

    for i in range(1, 4):
        month_start = subtract_months(current_month, i)
        month_end = subtract_months(current_month, i - 1)

        total = Income.objects.filter(
            user=request.user,
            deleted_at__isnull=True,
            date__gte=month_start,
            date__lt=month_end,
            type=Income.IncomeType.VARIABLE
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
        "expected_variable_income": expected_total,
    })



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def incomeList(request):

    period = request.query_params.get("period")

    incomes = Income.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
    )

    if period:

        try:
            selected_date = datetime.strptime(period, "%B %Y")

            incomes = incomes.filter(
                date__year=selected_date.year,
                date__month=selected_date.month,
            )

        except ValueError:
            return Response(
                {"error": "Invalid period. Use Month YYYY."},
                status=400,
            )

    incomes = incomes.values(
        "origin",
        "type",
        "category",
        "date",
        "amount",
        account_name=F("account__name"),
    ).order_by("-date")

    return Response({
        "income_list": list(incomes)
    })
