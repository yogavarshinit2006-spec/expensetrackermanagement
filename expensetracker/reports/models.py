from django.core.validators import MinValueValidator
from django.db import models


class Transaction(models.Model):
    class Kind(models.TextChoices):
        INCOME = 'income', 'Income'
        EXPENSE = 'expense', 'Expense'

    kind = models.CharField(max_length=7, choices=Kind.choices)
    description = models.CharField(max_length=120)
    category = models.CharField(max_length=60, db_index=True)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    date = models.DateField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-date', '-id')
        indexes = [models.Index(fields=('kind', 'date'), name='report_kind_date_idx')]

    def __str__(self):
        return f'{self.get_kind_display()}: {self.description} ({self.amount})'
