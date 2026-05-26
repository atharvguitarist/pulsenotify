from django.contrib.auth.models import User
from rest_framework import serializers

from .models import NotificationLog, PriceAlert


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)
    email = serializers.EmailField(required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('Username already exists.')
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', ''),
        )


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class PriceAlertSerializer(serializers.ModelSerializer):
    route = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = PriceAlert
        fields = ('id', 'origin', 'destination', 'route', 'threshold_price', 'status', 'created_at')
        read_only_fields = ('id', 'route', 'status', 'created_at')

    def get_route(self, obj):
        return f'{obj.origin}-{obj.destination}'

    def validate_origin(self, value):
        return value.upper().strip()

    def validate_destination(self, value):
        return value.upper().strip()


class NotificationLogSerializer(serializers.ModelSerializer):
    route = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = NotificationLog
        fields = ('id', 'route', 'triggered_price', 'message', 'notified_at')

    def get_route(self, obj):
        return f'{obj.alert.origin}-{obj.alert.destination}'
