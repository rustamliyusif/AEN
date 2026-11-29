import logging

import resend
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.html import escape, linebreaks
from django.utils.translation import gettext as _

from .forms import FeedbackForm

logger = logging.getLogger(__name__)


def send_feedback_email(feedback):
    if not (settings.RESEND_API_KEY and settings.DEFAULT_FROM_EMAIL and settings.FEEDBACK_RECEIVER_EMAIL):
        logger.warning("Resend is not configured; feedback %s saved without email.", feedback.pk)
        return
    resend.api_key = settings.RESEND_API_KEY
    resend.Emails.send({
        "from": settings.DEFAULT_FROM_EMAIL,
        "to": [settings.FEEDBACK_RECEIVER_EMAIL],
        "subject": "New AEN Feedback",
        "reply_to": feedback.email or None,
        "html": (
            f"<p><strong>Name:</strong> {escape(feedback.name or '-')}</p>"
            f"<p><strong>Email:</strong> {escape(feedback.email or '-')}</p>"
            f"<p><strong>Message:</strong></p>{linebreaks(escape(feedback.message))}"
        ),
    })


def home(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save()
            try:
                send_feedback_email(feedback)
            except Exception:
                logger.exception("Failed to send feedback email for feedback %s", feedback.pk)
            messages.success(request, _('Your message has been sent successfully!'))
            return redirect('core:home')
        messages.error(request, _('There was an error with your submission. Please check the form.'))
    else:
        form = FeedbackForm()

    return render(request, 'home.html', {'form': form})
