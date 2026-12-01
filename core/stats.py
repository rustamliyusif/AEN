from datetime import timedelta

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.template.response import TemplateResponse
from django.utils import timezone
from django.utils.translation import gettext as _

from .models import Click, Opportunity, Visit

RANGES = (7, 30, 90)


def _share(part, whole):
    return round(100 * part / whole) if whole else 0


def stats_view(request):
    if not request.user.has_perm('core.view_visit'):
        raise PermissionDenied

    try:
        days = int(request.GET.get('days', 30))
    except ValueError:
        days = 30
    if days not in RANGES:
        days = 30

    today = timezone.localdate()
    start_day = today - timedelta(days=days - 1)
    start = timezone.make_aware(timezone.datetime.combine(start_day, timezone.datetime.min.time()))
    prev_start = start - timedelta(days=days)

    visits = Visit.objects.filter(created_at__gte=start)
    clicks = Click.objects.filter(created_at__gte=start)
    prev_visits = Visit.objects.filter(created_at__gte=prev_start, created_at__lt=start)

    total_views = visits.count()
    total_visitors = visits.values('visitor').distinct().count()
    prev_views = prev_visits.count()
    whatsapp = clicks.filter(kind=Click.Kind.WHATSAPP).count()
    applies = clicks.filter(kind=Click.Kind.APPLY).count()
    shares = clicks.filter(kind=Click.Kind.SHARE).count()

    per_day = {day: 0 for day in (start_day + timedelta(n) for n in range(days))}
    visitors_per_day = dict(per_day)
    seen = set()
    for created_at, visitor in visits.values_list('created_at', 'visitor'):
        day = timezone.localtime(created_at).date()
        if day not in per_day:
            continue
        per_day[day] += 1
        if (day, visitor) not in seen:
            seen.add((day, visitor))
            visitors_per_day[day] += 1
    peak = max(per_day.values()) if per_day else 0
    daily = [
        {
            'day': day,
            'views': count,
            'visitors': visitors_per_day[day],
            'height': round(100 * count / peak) if peak else 0,
            'label': day.strftime('%d.%m'),
        }
        for day, count in per_day.items()
    ]
    step = 1 if days <= 7 else (5 if days <= 30 else 15)
    for n, row in enumerate(daily):
        row['show_label'] = (len(daily) - 1 - n) % step == 0

    sources = list(visits.values('source').annotate(n=Count('id')).order_by('-n'))
    labels = dict(Visit.Source.choices)
    source_peak = sources[0]['n'] if sources else 0
    for row in sources:
        row['label'] = labels.get(row['source'], row['source'])
        row['share'] = _share(row['n'], total_views)
        row['width'] = round(100 * row['n'] / source_peak) if source_peak else 0

    mobile = visits.filter(is_mobile=True).count()

    top = (
        Opportunity.objects
        .annotate(
            views=Count('visits', filter=Q(visits__created_at__gte=start), distinct=True),
            applies=Count('clicks', filter=Q(clicks__created_at__gte=start, clicks__kind=Click.Kind.APPLY), distinct=True),
            shares=Count('clicks', filter=Q(clicks__created_at__gte=start, clicks__kind=Click.Kind.SHARE), distinct=True),
        )
        .filter(Q(views__gt=0) | Q(applies__gt=0))
        .order_by('-views', '-applies')[:10]
    )
    top = list(top)
    top_peak = max((o.views for o in top), default=0)
    for o in top:
        o.width = round(100 * o.views / top_peak) if top_peak else 0

    if prev_views:
        change = round(100 * (total_views - prev_views) / prev_views)
    else:
        change = None

    context = {
        **admin.site.each_context(request),
        'title': _('Statistics'),
        'days': days,
        'ranges': RANGES,
        'start_day': start_day,
        'today': today,
        'total_views': total_views,
        'total_visitors': total_visitors,
        'change': change,
        'whatsapp': whatsapp,
        'applies': applies,
        'shares': shares,
        'daily': daily,
        'peak': peak,
        'sources': sources,
        'mobile_share': _share(mobile, total_views),
        'desktop_share': 100 - _share(mobile, total_views) if total_views else 0,
        'top': top,
    }
    return TemplateResponse(request, 'admin/stats.html', context)
