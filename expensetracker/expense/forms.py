from django import forms
from django.utils import timezone

from .models import Expense


class ExpenseForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['date'].initial = timezone.localdate()

    class Meta:
        model = Expense
        fields = [
            'title',
            'amount',
            'category',
            'date',
            'merchant',
            'payment_method',
            'notes',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Weekly groceries'}),
            'amount': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01', 'min': '0.01'}),
            'date': forms.DateInput(attrs={'type': 'date'}),
            'merchant': forms.TextInput(attrs={'placeholder': 'Where did you spend?'}),
            'notes': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add a note (optional)'}),
        }
