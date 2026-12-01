from django.contrib import admin, messages
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .forms import AccessCodeAdminForm, OpportunityAdminForm
from .telegram import TelegramError, is_configured as telegram_configured, send_opportunity
from .models import AccessCode, DailyQuiz, DailyWord, Feedback, Opportunity, Player, QuizQuestion

admin.site.site_header = _("AEN admin")
admin.site.site_title = _("AEN admin")
admin.site.index_title = _("Manage the site")


class DeadlineStatusFilter(admin.SimpleListFilter):
    title = _("Status")
    parameter_name = 'status'

    def lookups(self, request, model_admin):
        return [
            ('active', _("Active")),
            ('week', _("Ends within 7 days")),
            ('expired', _("Expired")),
        ]

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == 'active':
            return queryset.filter(deadline__gte=today) | queryset.filter(deadline__isnull=True)
        if self.value() == 'week':
            return queryset.filter(deadline__gte=today, deadline__lte=today + timezone.timedelta(days=7))
        if self.value() == 'expired':
            return queryset.filter(deadline__lt=today)
        return queryset


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    form = OpportunityAdminForm
    list_display = ('title', 'category', 'deadline_display', 'is_published', 'is_featured', 'telegram_done', 'link', 'post_links')
    list_editable = ('is_published', 'is_featured')
    list_filter = (DeadlineStatusFilter, 'category', 'is_published', 'is_featured')
    search_fields = ('title', 'organizer', 'location', 'summary')
    date_hierarchy = 'deadline'
    list_per_page = 50
    actions = ('publish', 'unpublish', 'post_telegram')
    readonly_fields = ('post_preview', 'telegram_status')
    fieldsets = (
        (None, {'fields': ('title', 'category', 'url', 'deadline')}),
        (_("Details"), {'fields': ('organizer', 'location', 'summary', 'description')}),
        (_("Visibility"), {'fields': ('is_published', 'is_featured', 'slug')}),
        (_("Instagram post"), {'fields': ('post_preview',)}),
        ('Telegram', {'fields': ('telegram_status', 'post_to_telegram')}),
    )

    def get_fieldsets(self, request, obj=None):
        sets = super().get_fieldsets(request, obj)
        if obj and obj.telegram_message_id:
            sets = [(name, {**opts, 'fields': tuple(f for f in opts['fields'] if f != 'post_to_telegram')}) for name, opts in sets]
        return sets

    @admin.display(description=_("Status"))
    def telegram_status(self, obj):
        if obj and obj.telegram_message_id:
            return _("Posted on %(date)s") % {'date': timezone.localtime(obj.telegram_posted_at).strftime('%d.%m.%Y %H:%M')}
        if not telegram_configured():
            return _("Telegram is not set up yet. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in Railway.")
        return _("Not posted yet")

    @admin.display(description='Telegram', boolean=True)
    def telegram_done(self, obj):
        return bool(obj.telegram_message_id)

    def _send(self, request, obj):
        if obj.telegram_message_id or not obj.is_published or obj.is_expired:
            return False
        try:
            send_opportunity(obj)
        except TelegramError as exc:
            self.message_user(request, str(exc), messages.WARNING)
            return False
        return True

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if form.cleaned_data.get('post_to_telegram') and telegram_configured():
            if self._send(request, obj):
                self.message_user(request, _("Posted to the Telegram channel."), messages.SUCCESS)

    @admin.action(description=_("Post selected to Telegram"))
    def post_telegram(self, request, queryset):
        if not telegram_configured():
            self.message_user(request, _("Telegram is not set up yet. Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in Railway."), messages.WARNING)
            return
        sent = sum(1 for obj in queryset if self._send(request, obj))
        skipped = queryset.count() - sent
        self.message_user(request, _("Posted: %(sent)s. Skipped (already posted, unpublished or expired): %(skipped)s.") % {'sent': sent, 'skipped': skipped}, messages.INFO)

    def get_urls(self):
        from .views import opportunity_post_image
        custom = [
            path('<int:pk>/post.png', self.admin_site.admin_view(opportunity_post_image), name='core_opportunity_post'),
        ]
        return custom + super().get_urls()

    def _post_url(self, obj, lang, download=False):
        url = reverse('admin:core_opportunity_post', args=[obj.pk]) + f'?lang={lang}'
        return url + '&download=1' if download else url

    @admin.display(description=_("Instagram post"))
    def post_links(self, obj):
        return format_html(
            '<a href="{}">AZ</a> · <a href="{}">EN</a>',
            self._post_url(obj, 'az', True), self._post_url(obj, 'en', True),
        )

    @admin.display(description=_("Preview"))
    def post_preview(self, obj):
        if not obj or not obj.pk:
            return _("Save the opportunity first. The post image will appear here.")
        return format_html(
            '<img src="{}" alt="" style="width:320px;height:320px;border-radius:12px;display:block;margin-bottom:10px">'
            '<a class="button" href="{}">{}</a> <a class="button" href="{}">{}</a>',
            self._post_url(obj, 'az') + f'&v={int(obj.updated_at.timestamp())}',
            self._post_url(obj, 'az', True), _("Download (AZ)"),
            self._post_url(obj, 'en', True), _("Download (EN)"),
        )

    @admin.display(description=_("Deadline"), ordering='deadline')
    def deadline_display(self, obj):
        if obj.deadline is None:
            return '—'
        if obj.is_expired:
            return format_html('<span style="color:#9b2c2c">{} ({})</span>', obj.deadline.strftime('%d.%m.%Y'), _("expired"))
        return obj.deadline.strftime('%d.%m.%Y')

    @admin.display(description=_("Link"))
    def link(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>', obj.url, _("Open"))

    @admin.action(description=_("Publish selected"))
    def publish(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description=_("Unpublish selected"))
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'short_message', 'created_at')
    search_fields = ('name', 'email', 'message')
    list_filter = ('created_at',)
    readonly_fields = ('name', 'email', 'message', 'created_at')

    @admin.display(description=_("Message"))
    def short_message(self, obj):
        return obj.message[:80] + ('…' if len(obj.message) > 80 else '')

    def has_add_permission(self, request):
        return False


@admin.register(AccessCode)
class AccessCodeAdmin(admin.ModelAdmin):
    form = AccessCodeAdminForm
    fields = ('status', 'new_code')
    readonly_fields = ('status',)

    @admin.display(description=_("Status"))
    def status(self, obj):
        if obj and obj.code_hash:
            return _("A code is set. Last changed: %(date)s") % {'date': timezone.localtime(obj.updated_at).strftime('%d.%m.%Y %H:%M')}
        return _("No code is set yet. Logging in with a code is turned off.")

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        from django.shortcuts import redirect
        obj = AccessCode.current()
        return redirect('admin:core_accesscode_change', obj.pk)


@admin.register(DailyWord)
class DailyWordAdmin(admin.ModelAdmin):
    list_display = ('day', 'word_upper', 'meaning')
    date_hierarchy = 'day'

    @admin.display(description=_("Word"), ordering='word')
    def word_upper(self, obj):
        return obj.word.upper()

    def changelist_view(self, request, extra_context=None):
        from .wordgame import builtin_word
        today = timezone.localdate()
        upcoming = []
        for n in range(7):
            day = today + timezone.timedelta(days=n)
            custom = DailyWord.objects.filter(day=day).first()
            upcoming.append((day, (custom.word if custom else builtin_word(day)).upper(), bool(custom)))
        extra_context = {**(extra_context or {}), 'upcoming_words': upcoming}
        return super().changelist_view(request, extra_context)


class QuizQuestionInline(admin.StackedInline):
    model = QuizQuestion
    extra = 5
    max_num = 10
    fields = ('order', 'text', ('option_a', 'option_b'), ('option_c', 'option_d'), 'correct', 'explanation')


@admin.register(DailyQuiz)
class DailyQuizAdmin(admin.ModelAdmin):
    list_display = ('day', 'question_count')
    date_hierarchy = 'day'
    inlines = [QuizQuestionInline]

    @admin.display(description=_("Questions"))
    def question_count(self, obj):
        return obj.questions.count()

    def changelist_view(self, request, extra_context=None):
        extra_context = {**(extra_context or {}), 'quiz_note': True}
        return super().changelist_view(request, extra_context)


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'hidden', 'created_at')
    list_editable = ('hidden',)
    list_filter = ('hidden',)
    search_fields = ('nickname',)
    fields = ('nickname', 'hidden', 'created_at')
    readonly_fields = ('created_at',)

    def has_add_permission(self, request):
        return False


_original_get_urls = admin.site.get_urls


def _get_urls():
    from .stats import stats_view
    return [path('stats/', admin.site.admin_view(stats_view), name='stats')] + _original_get_urls()


admin.site.get_urls = _get_urls
