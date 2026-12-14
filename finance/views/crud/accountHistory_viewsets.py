from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from ...models import  AccountHistory
from ...serializers import AccountHistorySerializer

class AccountHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = AccountHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AccountHistory.objects.filter(
            user=self.request.user,
            deleted_at__isnull=True,
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)