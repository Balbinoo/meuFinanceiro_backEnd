from ..models import Income
from rest_framework import serializers

class IncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Income
        fields = [
            "id",
            "account",
            "origin",
            "type",
            "category",
            "amount",
            "date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_account(self, account):
        request = self.context["request"]

        if account.user_id != request.user.id:
            raise serializers.ValidationError(
                "A conta selecionada não pertence ao usuário."
            )

        if account.deleted_at is not None:
            raise serializers.ValidationError(
                "Não é possível usar uma conta excluída."
            )

        return account
