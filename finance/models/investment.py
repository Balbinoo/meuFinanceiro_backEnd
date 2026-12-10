from django.db import models
from .account import Account

class Investment(models.Model):
    class InvestmentType(models.TextChoices):
        FIXED_INCOME = "Fixed Income", "Fixed Income"
        VARIABLE_INCOME = "Variable Income", "Variable Income"
        FUNDS = "Funds", "Funds"
        REAL_ESTATE = "Real Estate", "Real Estate"
        CRYPTOCURRENCY = "Cryptocurrency", "Cryptocurrency"
        COMMODITIES = "Commodities", "Commodities"
        OTHER = "Other", "Other"

    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="investments"
    )
    name = models.CharField(max_length=150)
    type = models.CharField(
        max_length=30,
        choices=InvestmentType.choices
    )
    invested = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)