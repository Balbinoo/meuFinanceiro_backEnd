from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Sum,F,Q
from django.utils import timezone

from datetime import date, datetime
from decimal import Decimal

from finance.utils.date_utils import subtract_months
from finance.models import Income, Investment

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

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def investmentsList(request):
    account = request.query_params.get("account")
    type = request.query_params.get("type")

    investments = Investment.objects.filter(
        account__user=request.user,
        deleted_at__isnull=True,
    )

    if account:
        investments = investments.filter(account__name=account)

    if type:
        investments = investments.filter(type=type)

    investments = investments.values(
        "name",
        "type",
        "invested",
        account_name=F("account__name"),
    ).order_by("-created_at")

    return Response({
        "investments_list": list(investments)
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def all_investment_types(request):
    investment_type = (
        Investment.objects
        .filter(
            account__user=request.user,
            deleted_at__isnull=True,
            type__isnull=False,
        )
        .values_list("type", flat=True)
        .distinct()
    )

    return Response({
        "investment_type_list": list(investment_type),
    })

@api_view(["GET"])
@permission_classes({IsAuthenticated})
def total_invested(request):
    total = Investment.objects.filter(
        account__user = request.user,
        deleted_at__isnull=True,
    ).aggregate(
        total_invested= Sum("invested")
    )

    return Response({
        "total_invested": total["total_invested"] or 0
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def investmentsListByType(request):

    investments = Investment.objects.filter(
        account__user=request.user,
        account__deleted_at__isnull=True,
        deleted_at__isnull=True,
    )

    investments = investments.values(
        "type"
    ).annotate(
        invested=Sum("invested")
    ).order_by("-invested")

    return Response({
        "investments_list_by_type": list(investments)
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def investmentsListByAccount(request):

    investments = Investment.objects.filter(
        account__user=request.user,
        account__deleted_at__isnull=True,
        deleted_at__isnull=True,
    )

    investments = investments.values(
        account_name=F("account__name"),
    ).annotate(
        invested=Sum("invested")
    ).order_by("-invested")

    return Response({
        "investments_list_by_account": list(investments)
    })

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def month_total_fixed_variable(request):
    today = timezone.localdate()

    monthly_income = Income.objects.filter(
        user=request.user,
        deleted_at__isnull=True,
        date__month=today.month,
        date__year=today.year,
    ).aggregate(
        total=Sum("amount"),
        fixed=Sum(
            "amount",
            filter=Q(type=Income.IncomeType.FIXED),
        ),
        variable=Sum(
            "amount",
            filter=Q(type=Income.IncomeType.VARIABLE),
        ),
    )

    return Response({
        "total": monthly_income["total"] or 0,
        "fixed": monthly_income["fixed"] or 0,
        "variable": monthly_income["variable"] or 0,
    })