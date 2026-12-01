import logging

import requests
from django.conf import settings
from django.utils import timezone, translation
from django.utils.html import escape
from django.utils.translation import gettext as _

from .images import render_post, to_png

logger = logging.getLogger(__name__)
API = 'https://api.telegram.org/bot{token}/{method}'
CAPTION_LIMIT = 1024


class TelegramError(Exception):
    pass


def is_configured():
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID)


def opportunity_url(opportunity, lang='az'):
    with translation.override(lang):
        return settings.SITE_URL + opportunity.get_absolute_url()


def build_caption(opportunity, lang='az'):
    with translation.override(lang):
        url = opportunity_url(opportunity, lang)
        lines = [f'<b>{escape(opportunity.title)}</b>', '']
        meta = [opportunity.get_category_display()]
        if opportunity.location:
            meta.append(opportunity.location)
        lines.append(escape(' · '.join(meta)))
        if opportunity.deadline:
            lines.append(escape(f"{_('Deadline')}: {opportunity.deadline.strftime('%d.%m.%Y')}"))
        tail = ['', f'<a href="{escape(url)}">{escape(_("Details and how to apply"))}</a>']
        summary = (opportunity.summary or '').strip()
        if summary:
            head_len = len('\n'.join(lines + [''] + tail))
            room = CAPTION_LIMIT - head_len - 4
            if room > 40:
                if len(summary) > room:
                    summary = summary[:room].rsplit(' ', 1)[0] + '…'
                lines += ['', escape(summary)]
        return '\n'.join(lines + tail)


def send_opportunity(opportunity, lang='az'):
    if not is_configured():
        raise TelegramError(_('Telegram is not set up. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in Railway.'))
    host = settings.SITE_URL.split('://', 1)[-1]
    photo = to_png(render_post(opportunity, host, lang))
    try:
        response = requests.post(
            API.format(token=settings.TELEGRAM_BOT_TOKEN, method='sendPhoto'),
            data={'chat_id': settings.TELEGRAM_CHAT_ID, 'caption': build_caption(opportunity, lang), 'parse_mode': 'HTML'},
            files={'photo': (f'aen-{opportunity.slug}.png', photo, 'image/png')},
            timeout=20,
        )
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        logger.exception('Telegram request failed')
        raise TelegramError(_('Could not reach Telegram. Try again in a minute.')) from exc
    if not payload.get('ok'):
        description = payload.get('description', '')
        logger.warning('Telegram refused the post: %s', description)
        raise TelegramError(_('Telegram refused the post: %(reason)s') % {'reason': description})
    opportunity.telegram_message_id = payload['result']['message_id']
    opportunity.telegram_posted_at = timezone.now()
    opportunity.save(update_fields=['telegram_message_id', 'telegram_posted_at'])
    return opportunity.telegram_message_id
