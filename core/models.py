from django.db import models
from django.urls import reverse
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class Feedback(models.Model):
    name = models.CharField(_("Name"), max_length=150, blank=True)
    email = models.EmailField(_("Email"), blank=True)
    message = models.TextField(_("Message"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("Feedback")
        verbose_name_plural = _("Feedbacks")
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name or _('Anonymous')} - {self.email or _('No email')}"


class OpportunityQuerySet(models.QuerySet):
    def visible(self):
        today = timezone.localdate()
        return self.filter(is_published=True).filter(Q(deadline__isnull=True) | Q(deadline__gte=today))


class Opportunity(models.Model):
    class Category(models.TextChoices):
        SCHOLARSHIP = 'scholarship', _('Scholarships')
        COMPETITION = 'competition', _('Hackathons and competitions')
        VOLUNTEERING = 'volunteering', _('Volunteering')
        EXCHANGE = 'exchange', _('Erasmus+ and trainings')
        OTHER = 'other', _('Other')

    title = models.CharField(_("Title"), max_length=200)
    slug = models.SlugField(_("Link name"), max_length=80, unique=True, blank=True, help_text=_("Filled in automatically from the title."))
    category = models.CharField(_("Category"), max_length=20, choices=Category.choices, default=Category.SCHOLARSHIP)
    organizer = models.CharField(_("Organizer"), max_length=150, blank=True)
    location = models.CharField(_("Location"), max_length=120, blank=True, help_text=_("Country, city or “Online”."))
    summary = models.TextField(_("Short description"), max_length=600, blank=True, help_text=_("One or two sentences. Shown on cards and in link previews."))
    description = models.TextField(_("Full description"), blank=True, help_text=_("Eligibility, what is covered, how to apply. Shown on the opportunity page. Leave a blank line between paragraphs."))
    deadline = models.DateField(_("Deadline"), null=True, blank=True, help_text=_("Leave empty if there is no deadline. Expired opportunities are hidden automatically."))
    url = models.URLField(_("Application link"), max_length=500)
    is_published = models.BooleanField(_("Published"), default=True)
    is_featured = models.BooleanField(_("Featured on home page"), default=False)
    created_at = models.DateTimeField(_("Added"), auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    telegram_message_id = models.BigIntegerField(null=True, blank=True, editable=False)
    telegram_posted_at = models.DateTimeField(null=True, blank=True, editable=False)

    objects = OpportunityQuerySet.as_manager()

    class Meta:
        verbose_name = _("Opportunity")
        verbose_name_plural = _("Opportunities")
        ordering = [models.F('deadline').asc(nulls_last=True), '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            from .utils import unique_slug
            self.slug = unique_slug(Opportunity, self.title, self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('core:opportunity_detail', args=[self.slug])

    @property
    def is_expired(self):
        return self.deadline is not None and self.deadline < timezone.localdate()

    @property
    def google_calendar_url(self):
        from datetime import timedelta
        from urllib.parse import urlencode
        from django.conf import settings
        from django.utils.translation import gettext as _
        if not self.deadline:
            return ''
        start = self.deadline.strftime('%Y%m%d')
        end = (self.deadline + timedelta(days=1)).strftime('%Y%m%d')
        url = settings.SITE_URL + self.get_absolute_url()
        query = urlencode({
            'action': 'TEMPLATE',
            'text': f"{_('Deadline')}: {self.title}",
            'dates': f'{start}/{end}',
            'details': f'{self.summary}\n\n{url}'.strip(),
            'location': self.location,
        })
        return f'https://calendar.google.com/calendar/render?{query}'

    @property
    def days_left(self):
        if self.deadline is None:
            return None
        return (self.deadline - timezone.localdate()).days


class Visit(models.Model):
    class Source(models.TextChoices):
        DIRECT = 'direct', _('Direct')
        INSTAGRAM = 'instagram', 'Instagram'
        LINKEDIN = 'linkedin', 'LinkedIn'
        WHATSAPP = 'whatsapp', 'WhatsApp'
        TELEGRAM = 'telegram', 'Telegram'
        FACEBOOK = 'facebook', 'Facebook'
        GOOGLE = 'google', _('Search engines')
        OTHER = 'other', _('Other sites')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    path = models.CharField(max_length=300)
    opportunity = models.ForeignKey(Opportunity, null=True, blank=True, on_delete=models.SET_NULL, related_name='visits')
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.DIRECT)
    is_mobile = models.BooleanField(default=False)
    visitor = models.CharField(max_length=16, db_index=True)

    class Meta:
        verbose_name = _("Visit")
        verbose_name_plural = _("Visits")


class Click(models.Model):
    class Kind(models.TextChoices):
        WHATSAPP = 'whatsapp', _('WhatsApp channel')
        APPLY = 'apply', _('Apply')
        SHARE = 'share', _('Share')
        SOCIAL = 'social', _('Instagram / LinkedIn')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    opportunity = models.ForeignKey(Opportunity, null=True, blank=True, on_delete=models.SET_NULL, related_name='clicks')
    path = models.CharField(max_length=300, blank=True)
    visitor = models.CharField(max_length=16, db_index=True)

    class Meta:
        verbose_name = _("Click")
        verbose_name_plural = _("Clicks")


class AccessCode(models.Model):
    code_hash = models.CharField(max_length=256, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Admin access code")
        verbose_name_plural = _("Admin access code")

    def __str__(self):
        return str(_("Admin access code"))

    @classmethod
    def current(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    def set_code(self, raw):
        from django.contrib.auth.hashers import make_password
        self.code_hash = make_password(raw)

    def check_code(self, raw):
        from django.contrib.auth.hashers import check_password
        return bool(self.code_hash) and check_password(raw, self.code_hash)


class DailyWord(models.Model):
    day = models.DateField(_("Date"), unique=True)
    word = models.CharField(_("Word"), max_length=5, help_text=_("Exactly 5 Azerbaijani letters."))
    meaning = models.CharField(_("Meaning"), max_length=200, blank=True, help_text=_("Shown after the game ends. Optional."))

    class Meta:
        verbose_name = _("Word of the day")
        verbose_name_plural = _("Words of the day")
        ordering = ['-day']

    def __str__(self):
        return f'{self.day:%d.%m.%Y} — {self.word.upper()}'

    def clean(self):
        from django.core.exceptions import ValidationError
        from .wordgame import is_valid_word, normalize
        self.word = normalize(self.word)
        if not is_valid_word(self.word):
            raise ValidationError({'word': _('Use exactly 5 letters of the Azerbaijani alphabet.')})


class Player(models.Model):
    token_hash = models.CharField(max_length=64, unique=True)
    nickname = models.CharField(_("Nickname"), max_length=20)
    hidden = models.BooleanField(_("Hidden from the leaderboard"), default=False)
    created_at = models.DateTimeField(_("Joined"), auto_now_add=True)

    class Meta:
        verbose_name = _("Player")
        verbose_name_plural = _("Players")
        ordering = ['nickname']

    def __str__(self):
        return self.nickname


class WordPlay(models.Model):
    day = models.DateField(db_index=True)
    visitor = models.CharField(max_length=16)
    solved = models.BooleanField(default=False)
    tries = models.PositiveSmallIntegerField()
    player = models.ForeignKey(Player, null=True, blank=True, on_delete=models.SET_NULL, related_name='word_plays')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('day', 'visitor')]
        verbose_name = _("Word game result")
        verbose_name_plural = _("Word game results")


class DailyQuiz(models.Model):
    day = models.DateField(_("Date"), unique=True)

    class Meta:
        verbose_name = _("Quiz of the day")
        verbose_name_plural = _("Quizzes of the day")
        ordering = ['-day']

    def __str__(self):
        return f'{self.day:%d.%m.%Y}'


class QuizQuestion(models.Model):
    class Choice(models.TextChoices):
        A = 'a', 'A'
        B = 'b', 'B'
        C = 'c', 'C'
        D = 'd', 'D'

    quiz = models.ForeignKey(DailyQuiz, on_delete=models.CASCADE, related_name='questions')
    order = models.PositiveSmallIntegerField(_("Order"), default=0)
    text = models.CharField(_("Question"), max_length=300)
    option_a = models.CharField('A', max_length=150)
    option_b = models.CharField('B', max_length=150)
    option_c = models.CharField('C', max_length=150)
    option_d = models.CharField('D', max_length=150)
    correct = models.CharField(_("Correct answer"), max_length=1, choices=Choice.choices)
    explanation = models.CharField(_("Explanation"), max_length=300, blank=True, help_text=_("Shown after answering. Optional."))

    class Meta:
        ordering = ['order', 'id']
        verbose_name = _("Question")
        verbose_name_plural = _("Questions")

    def __str__(self):
        return self.text


class QuizPlay(models.Model):
    day = models.DateField(db_index=True)
    visitor = models.CharField(max_length=16)
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    player = models.ForeignKey(Player, null=True, blank=True, on_delete=models.SET_NULL, related_name='quiz_plays')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('day', 'visitor')]
