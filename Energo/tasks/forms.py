from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from .models import Contract

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Имя пользователя',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

class ContractForm(forms.ModelForm):
    class Meta:
        model = Contract
        fields = ['contract_number', 'title', 'description', 'contractor_name', 'contractor_inn', 
                  'amount', 'date_signed', 'date_start', 'date_end', 'status', 'executor', 'group']
        widgets = {
            'contract_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Д-2024-001'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Краткое название договора'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Подробное описание'}),
            'contractor_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ООО "Контрагент"'}),
            'contractor_inn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234567890'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00'}),
            'date_signed': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'executor': forms.Select(attrs={'class': 'form-control'}),
            'group': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['executor'].queryset = User.objects.filter(is_active=True)
        self.fields['executor'].required = False
        self.fields['group'].required = False
        self.fields['amount'].required = False
        self.fields['contractor_inn'].required = False
        self.fields['description'].required = False
        
        # Устанавливаем значения по умолчанию для дат
        if not self.instance.pk:
            from datetime import date
            self.fields['date_signed'].initial = date.today()
            self.fields['date_start'].initial = date.today()

class ContractEditForm(forms.ModelForm):
    class Meta:
        model = Contract
        fields = ['contract_number', 'title', 'description', 'contractor_name', 'contractor_inn',
                  'amount', 'date_signed', 'date_start', 'date_end', 'status', 'executor', 'group']
        widgets = {
            'contract_number': forms.TextInput(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'contractor_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contractor_inn': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'date_signed': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'executor': forms.Select(attrs={'class': 'form-control'}),
            'group': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['executor'].queryset = User.objects.filter(is_active=True)
        self.fields['executor'].required = False
        self.fields['group'].required = False
        self.fields['amount'].required = False
        self.fields['contractor_inn'].required = False