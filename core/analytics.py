import hashlib
import re
from urllib.parse import urlparse

from django.conf import settings
from django.urls import Resolver404, resolve
from django.utils import timezone

from .models import Click, Opportunity, Visit

BOT_RE = re.compile(r'bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|curl|wget|python|headless|lighthouse', re.I)
MOBILE_RE = re.compile(r'Mobi|Android|iPhone|iPad', re.I)
SKIP_PREFIXES = ('/static/', '/media/', '/favicon')
TRACKED_VIEWS = {'home', 'opportunities', 'opportunity_detail', 'word_game', 'daily_quiz'}

SOURCES = [
    ('instagram', ('instagram.', 'l.instagram.')),
    ('linkedin', ('linkedin.', 'lnkd.in')),
    ('whatsapp', ('whatsapp.', 'wa.me')),
    ('telegram', ('t.me', 'telegram.')),
    ('facebook', ('facebook.', 'fb.', 'l.facebook.')),
    ('google', ('google.', 'bing.', 'yandex.', 'duckduckgo.', 'yahoo.')),
]


def client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return forwarded.split(',')[0].strip() or request.META.get('REMOTE_ADDR', '')


def visitor_id(request):
    day = timezone.localdate().isoformat()
    raw = f"{settings.SECRET_KEY}|{day}|{client_ip(request)}|{request.META.get('HTTP_USER_AGENT', '')}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def is_bot(request):
    ua = request.META.get('HTTP_USER_AGENT', '')
    return not ua or bool(BOT_RE.search(ua))


def classify_source(request):
    utm = request.GET.get('utm_source', '').lower()
    ref = request.META.get('HTTP_REFERER', '')
    host = urlparse(ref).netloc.lower() if ref else ''
    aliases = {'ig': 'instagram', 'li': 'linkedin', 'wa': 'whatsapp', 'tg': 'telegram', 'fb': 'facebook'}
    utm = aliases.get(utm, utm)
    for name, needles in SOURCES:
        if utm == name or (host and any(n in host for n in needles)):
            return name
    if not host or host == request.get_host().lower():
        return 'direct'
    return 'other'


class VisitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            self.record(request, response)
        except Exception:
            pass
        return response

    def record(self, request, response):
        if request.method != 'GET' or response.status_code != 200:
            return
        if request.path.startswith(SKIP_PREFIXES) or 'text/html' not in response.get('Content-Type', ''):
            return
        if getattr(request, 'user', None) is not None and request.user.is_authenticated and request.user.is_staff:
            return
        if is_bot(request):
            return
        try:
            match = resolve(request.path_info)
        except Resolver404:
            return
        if match.url_name not in TRACKED_VIEWS:
            return
        opportunity = None
        if match.url_name == 'opportunity_detail':
            opportunity = Opportunity.objects.filter(slug=match.kwargs.get('slug')).first()
        Visit.objects.create(
            path=request.path[:300],
            opportunity=opportunity,
            source=classify_source(request),
            is_mobile=bool(MOBILE_RE.search(request.META.get('HTTP_USER_AGENT', ''))),
            visitor=visitor_id(request),
        )


def record_click(request, kind, opportunity_id, path):
    if kind not in Click.Kind.values or is_bot(request):
        return False
    if getattr(request, 'user', None) is not None and request.user.is_authenticated and request.user.is_staff:
        return False
    opportunity = None
    if opportunity_id and str(opportunity_id).isdigit():
        opportunity = Opportunity.objects.filter(pk=int(opportunity_id)).first()
    Click.objects.create(kind=kind, opportunity=opportunity, path=(path or '')[:300], visitor=visitor_id(request))
    return True
