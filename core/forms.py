from django import forms
from django.utils.translation import gettext_lazy as _

from .models import AccessCode, Feedback, Opportunity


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



class AccessCodeForm(forms.Form):
    code = forms.CharField(
        label=_('Access code'),
        widget=forms.PasswordInput(attrs={'autocomplete': 'off', 'autofocus': True}),
    )


class AccessCodeAdminForm(forms.ModelForm):
    new_code = forms.CharField(
        label=_('New access code'),
        required=False,
        min_length=10,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text=_('At least 10 characters. Leave empty to keep the current code. Everyone who knows the old code loses access when you change it.'),
    )

    class Meta:
        model = AccessCode
        fields = []

    def save(self, commit=True):
        obj = super().save(commit=False)
        if self.cleaned_data.get('new_code'):
            obj.set_code(self.cleaned_data['new_code'])
        if commit:
            obj.save()
        return obj


class OpportunityAdminForm(forms.ModelForm):
    post_to_telegram = forms.BooleanField(
        label=_('Post to the Telegram channel when saved'),
        required=False,
        initial=True,
        help_text=_('Sent once, with the Instagram image. Only published opportunities with an open deadline are sent.'),
    )

    class Meta:
        model = Opportunity
        fields = '__all__'
