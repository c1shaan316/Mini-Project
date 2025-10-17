from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User
from django.conf import settings


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid credentials')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        full_name = request.POST.get('full_name')
        contact_number = request.POST.get('contact_number')
        year_of_study = request.POST.get('year_of_study') or None

        if not username or not password:
            messages.error(request, 'Username and password required')
        else:
            # Optional college domain enforcement
            if settings.COLLEGE_EMAIL_DOMAIN and email:
                domain_ok = email.lower().endswith('@' + settings.COLLEGE_EMAIL_DOMAIN.lower())
                if not domain_ok:
                    messages.error(request, f'Email must end with @{settings.COLLEGE_EMAIL_DOMAIN}')
                    return redirect('register')
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email,
            )
            user.full_name = full_name or ''
            user.contact_number = contact_number or ''
            if year_of_study:
                user.year_of_study = int(year_of_study)
            # Require admin approval before login
            user.is_active = False
            user.save()
            messages.success(request, 'Registration submitted. Await admin approval before login.')
            return redirect('login')
    return render(request, 'users/register.html')


@login_required
def profile_view(request):
    if request.method == 'POST':
        request.user.full_name = request.POST.get('full_name') or ''
        request.user.contact_number = request.POST.get('contact_number') or ''
        year_of_study = request.POST.get('year_of_study') or None
        request.user.year_of_study = int(year_of_study) if year_of_study else None
        request.user.save()
        messages.success(request, 'Profile updated')
        return redirect('profile')
    return render(request, 'users/profile.html')

# Create your views here.
