from django.contrib import admin

from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'source', 'status', 'created_at')
    list_filter = ('status', 'source')
    search_fields = ('name', 'phone', 'comment')
    readonly_fields = ('created_at', 'updated_at')
