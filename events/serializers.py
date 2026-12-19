from rest_framework import serializers
from .models import Event, Category


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event

        fields = [
            'id',
            'title',
            'description',
            'category',
            'organizer',
            'attendees',
            'price',
            'max_capacity',
            'is_active'
        ]

        read_only_fields = ['id']