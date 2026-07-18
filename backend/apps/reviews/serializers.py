from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    client_avatar = serializers.ImageField(source='client.avatar', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'client', 'client_name', 'client_avatar', 'car', 'repair',
            'review_type', 'rating', 'title', 'comment', 'is_approved',
            'is_featured', 'created_at',
        ]
        read_only_fields = ['client', 'is_approved', 'created_at']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)
