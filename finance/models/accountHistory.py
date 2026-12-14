from django.db import models
from .account import Account

class AccountHistory(models.Model):
    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="balance_history",
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    reference_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
