from django import forms
from django.utils import timezone

from .models import Budget


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ('category', 'month', 'amount')
        widgets = {
            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Groceries',
                'maxlength': '60',
            }),
            'month': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'month'},
                format='%Y-%m',
            ),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0.01',
                'step': '0.01',
                'placeholder': '0.00',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['month'].input_formats = ['%Y-%m']
        if not self.is_bound and not self.instance.pk:
            self.initial.setdefault('month', timezone.localdate().replace(day=1))

    def clean_category(self):
        return self.cleaned_data['category'].strip()

    def clean_month(self):
        return self.cleaned_data['month'].replace(day=1)


class BudgetMonthFilterForm(forms.Form):
    month = forms.DateField(
        input_formats=('%Y-%m',),
        widget=forms.DateInput(
            attrs={'class': 'form-control', 'type': 'month'},
            format='%Y-%m',
        ),
    )

    def clean_month(self):
        return self.cleaned_data['month'].replace(day=1)
