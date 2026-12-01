import logging

import resend
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone
from django.utils.translation import get_language
from django.views.decorators.cache import cache_page
from django.shortcuts import redirect, render
from django.utils.html import escape, linebreaks
from django.utils.translation import gettext as _

from .forms import AccessCodeForm, FeedbackForm
from .analytics import record_click, visitor_id
from .images import render_og, render_post, to_png
from .models import AccessCode, Opportunity, Player, QuizPlay, WordPlay
from .utils import az_fold
from . import quiz as quizgame, wordgame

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
    query = request.GET.get('q', '').strip()
    ending = request.GET.get('ending', '')
    valid = dict(Opportunity.Category.choices)

    items = Opportunity.objects.visible()
    if category in valid:
        items = items.filter(category=category)
    else:
        category = ''
    if ending == 'week':
        today = timezone.localdate()
        items = items.filter(deadline__gte=today, deadline__lte=today + timezone.timedelta(days=7))
    else:
        ending = ''

    items = list(items)
    if query:
        needle = az_fold(query)
        items = [
            o for o in items
            if needle in az_fold(' '.join([o.title, o.organizer, o.location, o.summary, o.description]))
        ]

    return render(request, 'opportunities.html', {
        'opportunities': items,
        'categories': Opportunity.Category.choices,
        'active_category': category,
        'query': query,
        'ending': ending,
        'has_filters': bool(category or query or ending),
    })


def opportunity_detail(request, slug):
    opportunity = get_object_or_404(Opportunity, slug=slug, is_published=True)
    related = Opportunity.objects.visible().filter(category=opportunity.category).exclude(pk=opportunity.pk)[:3]
    return render(request, 'opportunity_detail.html', {
        'opportunity': opportunity,
        'related': related,
        'share_url': request.build_absolute_uri(opportunity.get_absolute_url()),
    })


def _image_response(img, filename=None):
    response = HttpResponse(to_png(img), content_type='image/png')
    if filename:
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@cache_page(60 * 60)
def opportunity_og_image(request, slug):
    opportunity = get_object_or_404(Opportunity, slug=slug, is_published=True)
    return _image_response(render_og(opportunity, request.get_host(), get_language() or 'az'))


def opportunity_post_image(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk)
    lang = request.GET.get('lang', 'az')
    if lang not in ('az', 'en'):
        lang = 'az'
    filename = f'aen-{opportunity.slug}-{lang}.png' if request.GET.get('download') else None
    return _image_response(render_post(opportunity, request.get_host(), lang), filename)


EDITOR_GROUP = 'Editors'
CODE_USERNAME = 'aen-editor'
CODE_MAX_ATTEMPTS = 5
CODE_WINDOW_SECONDS = 60 * 60


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return forwarded.split(',')[0].strip() or request.META.get('REMOTE_ADDR', '')


def _code_user():
    User = get_user_model()
    user, created = User.objects.get_or_create(username=CODE_USERNAME, defaults={'is_staff': True, 'first_name': 'AEN'})
    if created:
        user.set_unusable_password()
    user.is_staff = True
    user.is_superuser = False
    user.is_active = True
    user.save()
    group = Group.objects.filter(name=EDITOR_GROUP).first()
    if group:
        user.groups.add(group)
    return user


@require_POST
def admin_code_login(request):
    attempts_key = f'admin-code-attempts:{_client_ip(request)}'
    attempts = cache.get(attempts_key, 0)
    if attempts >= CODE_MAX_ATTEMPTS:
        messages.error(request, _('Too many wrong attempts. Try again in an hour.'))
        return redirect('admin:login')

    form = AccessCodeForm(request.POST)
    access = AccessCode.objects.filter(pk=1).first()
    if form.is_valid() and access and access.check_code(form.cleaned_data['code'].strip()):
        cache.delete(attempts_key)
        login(request, _code_user(), backend='django.contrib.auth.backends.ModelBackend')
        next_url = request.POST.get('next', '')
        if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
            next_url = reverse('admin:index')
        return redirect(next_url)

    cache.set(attempts_key, attempts + 1, CODE_WINDOW_SECONDS)
    messages.error(request, _('This access code is not valid.'))
    return redirect('admin:login')


@csrf_exempt
@require_POST
def track_click(request):
    key = f'click-rate:{visitor_id(request)}'
    count = cache.get(key, 0)
    if count < 120:
        cache.set(key, count + 1, 60 * 60)
        record_click(request, request.POST.get('kind', ''), request.POST.get('opportunity', ''), request.POST.get('path', ''))
    return HttpResponse(status=204)


def word_game(request):
    today = timezone.localdate()
    return render(request, 'word_game.html', {
        'puzzle': wordgame.puzzle_number(today),
        'game_day': today.isoformat(),
        'length': wordgame.LENGTH,
        'max_tries': wordgame.MAX_TRIES,
    })


@require_POST
def word_check(request):
    import json
    from django.http import JsonResponse
    try:
        data = json.loads(request.body or '{}')
    except ValueError:
        return JsonResponse({'error': 'bad_request'}, status=400)
    today = timezone.localdate()
    if data.get('day') != today.isoformat():
        return JsonResponse({'error': 'new_day'}, status=409)
    guess = wordgame.normalize(data.get('guess', ''))
    if not wordgame.is_valid_word(guess):
        return JsonResponse({'error': 'invalid'}, status=400)
    try:
        attempt = max(1, min(wordgame.MAX_TRIES, int(data.get('attempt', 1))))
    except (TypeError, ValueError):
        attempt = 1
    answer, meaning = wordgame.word_for(today)
    result = wordgame.evaluate(guess, answer)
    solved = all(r == 'correct' for r in result)
    finished = solved or attempt >= wordgame.MAX_TRIES
    payload = {'result': result, 'solved': solved, 'finished': finished}
    if finished:
        payload['answer'] = answer
        payload['meaning'] = meaning
        from .analytics import is_bot
        if not is_bot(request):
            WordPlay.objects.get_or_create(
                day=today, visitor=visitor_id(request),
                defaults={'solved': solved, 'tries': attempt},
            )
    return JsonResponse(payload)


def daily_quiz(request):
    today = timezone.localdate()
    questions = quizgame.questions_for(today)
    public = [{'text': q['text'], 'options': q['options']} for q in questions]
    return render(request, 'daily_quiz.html', {
        'puzzle': quizgame.puzzle_number(today),
        'game_day': today.isoformat(),
        'questions': public,
    })


@require_POST
def quiz_answer(request):
    import json
    from django.http import JsonResponse
    try:
        data = json.loads(request.body or '{}')
        index = int(data.get('index'))
        choice = int(data.get('choice'))
    except (ValueError, TypeError):
        return JsonResponse({'error': 'bad_request'}, status=400)
    today = timezone.localdate()
    if data.get('day') != today.isoformat():
        return JsonResponse({'error': 'new_day'}, status=409)
    questions = quizgame.questions_for(today)
    if not 0 <= index < len(questions) or not 0 <= choice < 4:
        return JsonResponse({'error': 'bad_request'}, status=400)
    question = questions[index]
    correct = choice == question['answer']

    key = f'quiz-{today.isoformat()}'
    answers = request.session.get(key, {})
    answers.setdefault(str(index), correct)
    request.session[key] = answers

    finished = len(answers) >= len(questions)
    if finished:
        from .analytics import is_bot
        if not is_bot(request):
            QuizPlay.objects.get_or_create(
                day=today, visitor=visitor_id(request),
                defaults={'score': sum(1 for v in answers.values() if v), 'total': len(questions)},
            )
    return JsonResponse({'correct': correct, 'answer': question['answer'], 'explanation': question['explanation'], 'finished': finished})


def opportunity_calendar(request, slug):
    from datetime import timedelta
    opportunity = get_object_or_404(Opportunity, slug=slug, is_published=True)
    if not opportunity.deadline:
        raise Http404

    def esc(value):
        return str(value).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

    url = settings.SITE_URL + opportunity.get_absolute_url()
    start = opportunity.deadline.strftime('%Y%m%d')
    end = (opportunity.deadline + timedelta(days=1)).strftime('%Y%m%d')
    stamp = timezone.now().strftime('%Y%m%dT%H%M%SZ')
    summary = f"{_('Deadline')}: {opportunity.title}"
    description = f"{opportunity.summary}\n\n{url}".strip()
    lines = [
        'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//AEN//Opportunities//AZ', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
        'BEGIN:VEVENT',
        f'UID:aen-{opportunity.pk}-{start}@aenetwork.tech',
        f'DTSTAMP:{stamp}',
        f'DTSTART;VALUE=DATE:{start}',
        f'DTEND;VALUE=DATE:{end}',
        f'SUMMARY:{esc(summary)}',
        f'DESCRIPTION:{esc(description)}',
        f'URL:{url}',
    ]
    if opportunity.location:
        lines.append(f'LOCATION:{esc(opportunity.location)}')
    for days in (3, 1):
        lines += ['BEGIN:VALARM', 'ACTION:DISPLAY', f'DESCRIPTION:{esc(summary)}', f'TRIGGER:-P{days}D', 'END:VALARM']
    lines += ['END:VEVENT', 'END:VCALENDAR']
    def fold(line):
        out, current = [], ''
        for ch in line:
            if len((current + ch).encode()) > 74:
                out.append(current)
                current = ' ' + ch
            else:
                current += ch
        out.append(current)
        return '\r\n'.join(out)

    response = HttpResponse('\r\n'.join(fold(l) for l in lines) + '\r\n', content_type='text/calendar; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="aen-{opportunity.slug[:40]}.ics"'
    return response


def opportunity_cards(request):
    ids = [int(x) for x in request.GET.get('ids', '').split(',') if x.strip().isdigit()][:60]
    items = Opportunity.objects.visible().filter(pk__in=ids) if ids else Opportunity.objects.none()
    return render(request, '_opportunity_cards.html', {'opportunities': items})


def saved_opportunities(request):
    return render(request, 'saved.html')


def _player_from(request, data):
    from .leaderboard import token_hash
    token = str(data.get('token', ''))
    if not 16 <= len(token) <= 64:
        return None
    return Player.objects.filter(token_hash=token_hash(token)).first()


@require_POST
def games_join(request):
    import json
    from django.http import JsonResponse
    from .leaderboard import clean_nickname, token_hash, weekly_board
    try:
        data = json.loads(request.body or '{}')
    except ValueError:
        return JsonResponse({'error': 'bad_request'}, status=400)
    token = str(data.get('token', ''))
    if not 16 <= len(token) <= 64:
        return JsonResponse({'error': 'bad_request'}, status=400)

    rate_key = f'games-join:{visitor_id(request)}'
    if cache.get(rate_key, 0) >= 30:
        return JsonResponse({'error': 'slow_down'}, status=429)
    cache.set(rate_key, cache.get(rate_key, 0) + 1, 60 * 60)

    player = Player.objects.filter(token_hash=token_hash(token)).first()
    if 'nickname' in data:
        nickname = clean_nickname(data.get('nickname'))
        if not nickname:
            return JsonResponse({'error': 'nickname'}, status=400)
        if player is None:
            player = Player.objects.create(token_hash=token_hash(token), nickname=nickname)
        elif player.nickname != nickname:
            player.nickname = nickname
            player.save(update_fields=['nickname'])
    if player is None:
        return JsonResponse({'error': 'unknown_player'}, status=404)

    today = timezone.localdate()
    visitor = visitor_id(request)
    WordPlay.objects.filter(day=today, visitor=visitor, player__isnull=True).update(player=player)
    QuizPlay.objects.filter(day=today, visitor=visitor, player__isnull=True).update(player=player)
    return JsonResponse({'nickname': player.nickname, 'board': weekly_board(me=player)})


def games_board(request):
    from django.http import JsonResponse
    from .leaderboard import weekly_board
    player = _player_from(request, request.GET)
    return JsonResponse({'board': weekly_board(me=player)})
