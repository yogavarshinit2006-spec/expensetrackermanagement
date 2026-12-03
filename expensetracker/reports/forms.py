from django import forms

from .models import Transaction


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ('kind', 'description', 'category', 'amount', 'date')
        widgets = {
            'kind': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Monthly salary',
            }),
            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Salary, Groceries',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0.01',
                'step': '0.01',
                'placeholder': '0.00',
            }),
            'date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d',
            ),
        }


class ReportFilterForm(forms.Form):
    PERIOD_CHOICES = (
        ('this_month', 'This month'),
        ('last_month', 'Last month'),
        ('this_year', 'This year'),
        ('all', 'All time'),
        ('custom', 'Custom range'),
    )
    KIND_CHOICES = (
        ('', 'All types'),
        (Transaction.Kind.INCOME, 'Income'),
        (Transaction.Kind.EXPENSE, 'Expenses'),
    )

    period = forms.ChoiceField(
        choices=PERIOD_CHOICES,
        required=False,
        initial='this_month',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    date_from = forms.DateField(
        required=False,
        input_formats=('%Y-%m-%d',),
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    date_to = forms.DateField(
        required=False,
        input_formats=('%Y-%m-%d',),
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    kind = forms.ChoiceField(
        choices=KIND_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    category = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    def __init__(self, *args, **kwargs):
        categories = kwargs.pop('categories', ())
        super().__init__(*args, **kwargs)
        self.fields['category'].choices = [('', 'All categories')] + [
            (category, category) for category in categories
        ]

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')
        if date_from and date_to and date_from > date_to:
            self.add_error('date_to', 'The end date must be on or after the start date.')
        return cleaned_data
