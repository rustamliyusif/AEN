import logging

import resend
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.html import escape, linebreaks
from django.utils.translation import gettext as _

from .forms import FeedbackForm
from .models import Opportunity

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
            messages.success(request, _('Message sent. Thank you for writing to us.'))
            return redirect('core:home')
        messages.error(request, _('Message not sent. Write your message and try again.'))
    else:
        form = FeedbackForm()

    featured = list(Opportunity.objects.visible().filter(is_featured=True)[:3])
    if len(featured) < 3:
        extra = Opportunity.objects.visible().exclude(pk__in=[o.pk for o in featured])[:3 - len(featured)]
        featured += list(extra)
    return render(request, 'home.html', {'form': form, 'latest_opportunities': featured})


def opportunities(request):
    category = request.GET.get('category', '')
    valid = dict(Opportunity.Category.choices)
    items = Opportunity.objects.visible()
    if category in valid:
        items = items.filter(category=category)
    else:
        category = ''
    return render(request, 'opportunities.html', {
        'opportunities': items,
        'categories': Opportunity.Category.choices,
        'active_category': category,
    })
