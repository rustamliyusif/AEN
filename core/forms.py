from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Feedback


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'field',
                'placeholder': _('Name (optional)'),
                'aria-label': _('Name (optional)'),
                'autocomplete': 'name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'field',
                'placeholder': _('Email (to get a reply)'),
                'aria-label': _('Email (to get a reply)'),
                'autocomplete': 'email',
            }),
            'message': forms.Textarea(attrs={
                'class': 'field min-h-[160px] resize-y',
                'rows': 6,
                'placeholder': _('Your message'),
                'aria-label': _('Your message'),
                'required': 'required',
            }),
        }
        labels = {
            'name': '',
            'email': '',
            'message': '',
        }
