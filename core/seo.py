from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.utils import translation
from django.utils.html import escape
from django.views.decorators.cache import cache_page

from .models import Opportunity

LANGS = [code for code, _name in settings.LANGUAGES]


def _url(name, lang, *args):
    with translation.override(lang):
        return settings.SITE_URL + reverse(name, args=args)


@cache_page(60 * 60 * 24)
def robots_txt(request):
    lines = ['User-agent: *', 'Allow: /']
    for lang in LANGS:
        lines += [f'Disallow: /{lang}/admin/', f'Disallow: /{lang}/admin-code/', f'Disallow: /{lang}/t/', f'Disallow: /{lang}/saved/', f'Disallow: /{lang}/games/']
    lines += ['', f'Sitemap: {settings.SITE_URL}/sitemap.xml', '']
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')


@cache_page(60 * 30)
def sitemap_xml(request):
    entries = [
        ('core:home', (), None, '1.0'),
        ('core:word_game', (), None, '0.7'),
        ('core:daily_quiz', (), None, '0.7'),
        ('core:opportunities', (), Opportunity.objects.visible().order_by('-updated_at').values_list('updated_at', flat=True).first(), '0.9'),
    ]
    for opp in Opportunity.objects.visible().order_by('-updated_at'):
        entries.append(('core:opportunity_detail', (opp.slug,), opp.updated_at, '0.8'))

    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for name, args, lastmod, priority in entries:
        urls = {lang: _url(name, lang, *args) for lang in LANGS}
        for lang in LANGS:
            out.append('  <url>')
            out.append(f'    <loc>{escape(urls[lang])}</loc>')
            for alt in LANGS:
                out.append(f'    <xhtml:link rel="alternate" hreflang="{alt}" href="{escape(urls[alt])}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{escape(urls["az"])}"/>')
            if lastmod:
                out.append(f'    <lastmod>{lastmod.date().isoformat()}</lastmod>')
            out.append(f'    <priority>{priority}</priority>')
            out.append('  </url>')
    out.append('</urlset>')
    return HttpResponse('\n'.join(out), content_type='application/xml; charset=utf-8')


def seo_context(request):
    path = request.path
    rest = path
    for lang in LANGS:
        prefix = f'/{lang}/'
        if path.startswith(prefix):
            rest = path[len(prefix) - 1:]
            break
    alternates = [(lang, f'{settings.SITE_URL}/{lang}{rest}') for lang in LANGS]
    current = translation.get_language() or 'az'
    return {
        'SITE_URL': settings.SITE_URL,
        'CANONICAL_URL': f'{settings.SITE_URL}/{current}{rest}',
        'ALTERNATE_URLS': alternates,
        'DEFAULT_URL': f'{settings.SITE_URL}/az{rest}',
    }
