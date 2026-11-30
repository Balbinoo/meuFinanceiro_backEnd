from django.db import models
from django.conf import settings
from .account import Account

class Expense(models.Model):

    class Category(models.TextChoices):
        FOOD = "Food", "Food"
        TRANSPORT = "Transport", "Transport"
        HOUSING = "Housing", "Housing"
        HEALTH = "Health", "Health"
        EDUCATION = "Education", "Education"
        ENTERTAINMENT = "Entertainment", "Entertainment"
        SHOPPING = "Shopping", "Shopping"
        OTHER = "Other", "Other"

    class ExpenseType(models.TextChoices):
        FIXED = "Fixed", "Fixed"
        VARIABLE = "Variable", "Variable"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="expenses",
    )

    account = models.ForeignKey(
        Account,
        on_delete=models.PROTECT,
        related_name="expenses",
    )

    store = models.CharField(max_length=150, blank=True)
    name = models.CharField(max_length=150)

    category = models.CharField(
        max_length=50,
        choices=Category.choices,
    )

    type = models.CharField(
        max_length=30,
        choices=ExpenseType.choices,
    )

    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    