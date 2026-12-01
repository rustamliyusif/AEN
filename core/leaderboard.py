import hashlib
import re
from datetime import timedelta

from django.utils import timezone

from .models import Player, QuizPlay, WordPlay

NICK_RE = re.compile(r"^[\w .\-]{2,20}$", re.UNICODE)
BLOCKED = ('http', 'www', '.com', '.az', 't.me', '@')


def token_hash(token):
    return hashlib.sha256(f'aen-player|{token}'.encode()).hexdigest()


def clean_nickname(raw):
    nick = re.sub(r'\s+', ' ', (raw or '').strip())
    if not NICK_RE.match(nick) or any(b in nick.lower() for b in BLOCKED):
        return None
    return nick


def week_bounds(today=None):
    today = today or timezone.localdate()
    start = today - timedelta(days=today.weekday())
    return start, start + timedelta(days=6)


def word_points(play):
    return 7 - play.tries if play.solved else 0


def weekly_board(limit=10, me=None):
    start, end = week_bounds()
    totals = {}
    for play in WordPlay.objects.filter(day__range=(start, end), player__isnull=False, player__hidden=False).select_related('player'):
        row = totals.setdefault(play.player_id, {'player': play.player, 'points': 0, 'games': 0})
        row['points'] += word_points(play)
        row['games'] += 1
    for play in QuizPlay.objects.filter(day__range=(start, end), player__isnull=False, player__hidden=False).select_related('player'):
        row = totals.setdefault(play.player_id, {'player': play.player, 'points': 0, 'games': 0})
        row['points'] += play.score
        row['games'] += 1
    rows = sorted(totals.values(), key=lambda r: (-r['points'], -r['games'], r['player'].created_at))
    out, my_row = [], None
    for rank, row in enumerate(rows, 1):
        item = {'rank': rank, 'nickname': row['player'].nickname, 'points': row['points'], 'games': row['games'], 'me': bool(me and row['player'].pk == me.pk)}
        if rank <= limit:
            out.append(item)
        if item['me']:
            my_row = item
    return {'rows': out, 'me': my_row, 'start': start.strftime('%d.%m'), 'end': end.strftime('%d.%m')}
