from rest_framework import generics, permissions
from .models import TextDocument
from .serializers import TextDocumentSerializer

class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user

class DocumentListCreate(generics.ListCreateAPIView):
    serializer_class = TextDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # 본인 것만
        return TextDocument.objects.filter(owner=self.request.user)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request  # create에서 owner 세팅용
        return ctx

class DocumentDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TextDocumentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        # 본인 것만 접근 가능
        return TextDocument.objects.filter(owner=self.request.user)
