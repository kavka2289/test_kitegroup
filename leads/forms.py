from django import forms

from .models import Lead


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ('name', 'phone', 'source', 'comment')
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Иван Иванов',
                'autocomplete': 'name',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+7 999 123-45-67',
                'autocomplete': 'tel',
            }),
            'comment': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Что нужно клиенту, удобное время звонка…',
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError('Укажите телефон не короче 10 цифр.')
        return phone

    def clean_name(self):
        return self.cleaned_data['name'].strip()


class StatusFilterForm(forms.Form):
    status = forms.ChoiceField(
        label='Статус',
        required=False,
        choices=[('', 'Все статусы')] + list(Lead.Status.choices),
    )
