from django.db import models
from django.conf import settings


class Event(models.Model):
    ON_STAGE = 'ON'
    OFF_STAGE = 'OFF'
    EVENT_TYPE_CHOICES = [
        (ON_STAGE, 'On-stage'),
        (OFF_STAGE, 'Off-stage'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=200)
    event_type = models.CharField(max_length=3, choices=EVENT_TYPE_CHOICES)
    rules = models.TextField(blank=True)
    is_team_based = models.BooleanField(default=False)
    team_size = models.PositiveSmallIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class Team(models.Model):
    name = models.CharField(max_length=150)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='teams')
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='teams')

    def __str__(self) -> str:
        return f"{self.name} - {self.event.title}"


class Participation(models.Model):
    """Tracks user participation in events, including team membership.

    Invariants:
    - A user can have multiple participations but must respect on/off stage limits.
    - For team-based on-stage events, joining reduces remaining on-stage entries for all members.
    """

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='participations')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='participations')
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='participations')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self) -> str:
        return f"{self.user.username} -> {self.event.title}"


class Announcement(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.title


class Result(models.Model):
    event = models.OneToOneField(Event, on_delete=models.CASCADE, related_name='result')
    first_place = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='first_place_results')
    second_place = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='second_place_results')
    third_place = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='third_place_results')

    def __str__(self) -> str:
        return f"Result - {self.event.title}"

# Create your models here.
