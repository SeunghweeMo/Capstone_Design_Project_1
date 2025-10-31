from django.urls import path
from .views import DocumentListCreate, DocumentDetail

urlpatterns = [
    path('', DocumentListCreate.as_view(), name='doc-list-create'),     # /api/docs/
    path('<int:pk>/', DocumentDetail.as_view(), name='doc-detail'),     # /api/docs/1/
]
