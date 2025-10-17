from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('events/<int:event_id>/join/', views.join_event, name='join_event'),
    path('events/<int:event_id>/leave/', views.leave_event, name='leave_event'),
    path('admin/events/new/', views.admin_event_create, name='admin_event_create'),
    path('events/<int:event_id>/teams/new/', views.create_team, name='create_team'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
]
