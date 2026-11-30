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
                'placeholder': _('Your Name (Optional)'),
                'aria-label': _('Your Name (Optional)'),
                'autocomplete': 'name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'field',
                'placeholder': _('Your Email (Optional)'),
                'aria-label': _('Your Email (Optional)'),
                'autocomplete': 'email',
            }),
            'message': forms.Textarea(attrs={
                'class': 'field min-h-[160px] resize-y',
                'rows': 6,
                'placeholder': _('Your Message *'),
                'aria-label': _('Your Message *'),
                'required': 'required',
            }),
        }
        labels = {
            'name': '',
            'email': '',
            'message': '',
        }
