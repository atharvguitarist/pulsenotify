from django.contrib import admin

from .models import NotificationLog, PriceAlert, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'origin', 'destination', 'threshold_price', 'status', 'created_at')
    list_filter = ('status', 'origin', 'destination')
    search_fields = ('user__username', 'origin', 'destination')


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'alert', 'triggered_price', 'notified_at')
    search_fields = ('message', 'alert__origin', 'alert__destination')
