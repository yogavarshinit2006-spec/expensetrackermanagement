from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'description', 'kind', 'category', 'amount')
    list_filter = ('kind', 'category', 'date')
    search_fields = ('description', 'category')
    date_hierarchy = 'date'
