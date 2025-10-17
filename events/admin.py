from django.contrib import admin
from .models import Event, Team, Participation, Announcement, Result
from django.utils.html import format_html


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "event_type", "date", "time", "venue", "is_team_based", "team_size")
    list_filter = ("event_type", "is_team_based", "date")
    search_fields = ("title", "description", "venue")


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "event")
    search_fields = ("name",)


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = ("user", "event", "team", "joined_at")
    list_filter = ("event__event_type",)
    search_fields = ("user__username", "event__title")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "created_by", "created_at")
    search_fields = ("title", "content")


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ("event", "first_place", "second_place", "third_place")

# Register your models here.
