from django import forms
from django.contrib.auth.forms import UserCreationForm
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


class AdminSignupForm(UserCreationForm):
    email = forms.EmailField(label=_('Email'))
    invite_code = forms.CharField(label=_('Invite code'), widget=forms.PasswordInput(render_value=True))

    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'field'
        self.fields['username'].widget.attrs['autocomplete'] = 'username'
        self.fields['email'].widget.attrs['autocomplete'] = 'email'
        self.fields['invite_code'].widget.attrs['autocomplete'] = 'off'
