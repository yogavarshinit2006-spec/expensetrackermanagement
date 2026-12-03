from django.core.validators import MinValueValidator
from django.db import models


class Budget(models.Model):
    category = models.CharField(max_length=60)
    month = models.DateField(db_index=True)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )

    class Meta:
        ordering = ('category',)
        constraints = [
            models.UniqueConstraint(
                fields=('category', 'month'),
                name='budgets_category_month_uniq',
            ),
        ]

    def save(self, *args, **kwargs):
        self.month = self.month.replace(day=1)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.category} · {self.month:%B %Y}'
