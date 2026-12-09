from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from ...models import  Investment
from ...serializers import investment_serializers

class InvestmentViewSet(viewsets.ModelViewSet):
    serializer_class = investment_serializers
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Investment.objects.filter(
            user=self.request.user,
            deleted_at__isnull=True,
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
