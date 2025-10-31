from rest_framework import serializers
from .models import TextDocument

class TextDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TextDocument
        fields = ['id', 'title', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        # 요청 유저를 owner로 지정
        user = self.context['request'].user
        return TextDocument.objects.create(owner=user, **validated_data)
