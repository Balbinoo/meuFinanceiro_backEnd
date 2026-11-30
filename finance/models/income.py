from django.db import models
from django.conf import settings
from .account import Account

class Income(models.Model):

    class Category(models.TextChoices):
        SALARY = "Salary", "Salary"
        DEVOLUTION = "Devolution", "Devolution"
        BONUS = "Bonus", "Bonus"
        BORROWING = "Borrowing", "Borrowing"
        FREELANCE = "Freelance", "Freelance"
        INVESTMENTS = "Investments", "Investments"
        RENTAL_INCOME = "Rental Income", "Rental Income"
        DIVIDENDS = "Dividends", "Dividends"
        INTEREST = "Interest", "Interest"
        PENSION = "Pension", "Pension"
        CASHBACK = "Cashback", "Cashback"
        GIFT = "Gift", "Gift"
        SALE = "Sale", "Sale"
        OTHER = "Other", "Other"


    class IncomeType(models.TextChoices):
        FIXED = "Fixed", "Fixed"
        VARIABLE = "Variable", "Variable"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="incomes",
    )
    account = models.ForeignKey(
        Account,
        on_delete=models.PROTECT,
        related_name="incomes",
    )
    origin = models.CharField(max_length=150)

    type = models.CharField(
        max_length=30,
        choices=IncomeType.choices,
    )

    category = models.CharField(
        max_length=50,
        choices=Category.choices,
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

