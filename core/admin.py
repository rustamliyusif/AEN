from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Feedback, Opportunity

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
    list_display = ('title', 'category', 'deadline_display', 'is_published', 'is_featured', 'link')
    list_editable = ('is_published', 'is_featured')
    list_filter = (DeadlineStatusFilter, 'category', 'is_published', 'is_featured')
    search_fields = ('title', 'organizer', 'location', 'summary')
    date_hierarchy = 'deadline'
    list_per_page = 50
    actions = ('publish', 'unpublish')
    fieldsets = (
        (None, {'fields': ('title', 'category', 'url', 'deadline')}),
        (_("Details"), {'fields': ('organizer', 'location', 'summary')}),
        (_("Visibility"), {'fields': ('is_published', 'is_featured')}),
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
