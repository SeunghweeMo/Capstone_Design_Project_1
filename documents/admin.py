from django.contrib import admin
from .models import TextDocument

@admin.register(TextDocument)
class TextDocumentAdmin(admin.ModelAdmin):
    list_display = ('id','title','owner','updated_at')
    search_fields = ('title','owner__email')
