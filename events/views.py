from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count
from .models import Event, Participation, Team, Announcement, Result
from users.models import User


def home(request):
    announcements = Announcement.objects.order_by('-created_at')[:5]
    events = Event.objects.order_by('date', 'time')
    return render(request, 'events/home.html', {
        'events': events,
        'announcements': announcements,
    })


def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
def join_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Enforce limits
    on_stage_count = Participation.objects.filter(user=request.user, event__event_type=Event.ON_STAGE).count()
    off_stage_count = Participation.objects.filter(user=request.user, event__event_type=Event.OFF_STAGE).count()

    if event.event_type == Event.ON_STAGE and on_stage_count >= 3:
        messages.error(request, 'You have reached the maximum of 3 On-stage events.')
        return redirect('home')
    if event.event_type == Event.OFF_STAGE and off_stage_count >= 5:
        messages.error(request, 'You have reached the maximum of 5 Off-stage events.')
        return redirect('home')

    Participation.objects.get_or_create(user=request.user, event=event)
    messages.success(request, 'Joined event successfully!')
    return redirect('home')


@login_required
def leave_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    Participation.objects.filter(user=request.user, event=event).delete()
    messages.success(request, 'Left event successfully!')
    return redirect('home')


@login_required
@user_passes_test(is_admin)
def admin_event_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        date = request.POST.get('date')
        time = request.POST.get('time')
        venue = request.POST.get('venue')
        event_type = request.POST.get('event_type')
        rules = request.POST.get('rules')
        is_team_based = bool(request.POST.get('is_team_based'))
        team_size = int(request.POST.get('team_size') or 1)

        Event.objects.create(
            title=title,
            description=description,
            date=date,
            time=time,
            venue=venue,
            event_type=event_type,
            rules=rules,
            is_team_based=is_team_based,
            team_size=team_size,
        )
        messages.success(request, 'Event created!')
        return redirect('home')

    return render(request, 'events/admin_event_form.html')


@login_required
def create_team(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if not event.is_team_based or event.event_type != Event.ON_STAGE:
        messages.error(request, 'Teams are only for team-based On-stage events.')
        return redirect('home')

    if request.method == 'POST':
        team_name = request.POST.get('name')
        member_usernames = [u.strip() for u in (request.POST.get('members') or '').split(',') if u.strip()]
        if request.user.username not in member_usernames:
            member_usernames.append(request.user.username)

        if len(member_usernames) > event.team_size:
            messages.error(request, f'Maximum team size is {event.team_size}.')
            return redirect('create_team', event_id=event.id)

        members = list(User.objects.filter(username__in=member_usernames))
        if len(members) != len(member_usernames):
            messages.error(request, 'One or more users not found.')
            return redirect('create_team', event_id=event.id)

        # Enforce on-stage limits for all members
        for member in members:
            on_stage_count = Participation.objects.filter(user=member, event__event_type=Event.ON_STAGE).count()
            if on_stage_count >= 3:
                messages.error(request, f'{member.username} has reached the 3 On-stage limit.')
                return redirect('create_team', event_id=event.id)

        team = Team.objects.create(name=team_name or f"Team {request.user.username}", event=event)
        team.members.set(members)

        # Create participation for each member
        for member in members:
            Participation.objects.get_or_create(user=member, event=event, defaults={'team': team})

        messages.success(request, 'Team created and joined!')
        return redirect('home')

    return render(request, 'events/team_form.html', {'event': event})


def leaderboard(request):
    # Points config (could be moved to settings)
    points = {
        'participation': 1,
        'first': 5,
        'second': 3,
        'third': 1,
    }

    # Initialize totals by year
    totals = {1: 0, 2: 0, 3: 0, 4: 0}

    # Participation points
    for p in Participation.objects.select_related('user'):
        if p.user.year_of_study in totals:
            totals[p.user.year_of_study] += points['participation']

    # Result points
    for r in Result.objects.select_related('event'):
        placements = [
            ('first_place', points['first']),
            ('second_place', points['second']),
            ('third_place', points['third']),
        ]
        for field, pts in placements:
            user = getattr(r, field)
            if user and user.year_of_study in totals:
                totals[user.year_of_study] += pts

    # Convert to sorted list for display
    ranking = sorted([
        {'year': year, 'points': pts}
        for year, pts in totals.items()
    ], key=lambda x: x['points'], reverse=True)

    return render(request, 'events/leaderboard.html', {'ranking': ranking})

# Create your views here.
