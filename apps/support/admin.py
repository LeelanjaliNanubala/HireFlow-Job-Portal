from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'full_name', 'email', 'is_handled', 'created_at')
    list_filter = ('is_handled',)
    search_fields = ('subject', 'full_name', 'email')
    readonly_fields = ('full_name', 'email', 'subject', 'message', 'created_at')

    def has_add_permission(self, request):
        return False
