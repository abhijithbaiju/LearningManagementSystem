from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import IntegrityError

from .models import Profile, Class

# Create your views here.

def register_view(request):
    classes = Class.objects.all()
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'student')
        class_id = request.POST.get('class') if role == 'student' else None

        # Validate inputs
        if not username or not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'accounts/register.html', {'classes': classes})

        # Validate class selection for students
        if role == 'student' and not class_id:
            messages.error(request, 'Students must select a class.')
            return render(request, 'accounts/register.html', {'classes': classes})

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose a different username.')
            return render(request, 'accounts/register.html', {'classes': classes})

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered. Please use a different email.')
            return render(request, 'accounts/register.html', {'classes': classes})

        # Create user and profile
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            
            # Assign class if student
            class_obj = None
            if role == 'student':
                try:
                    class_obj = Class.objects.get(id=class_id)
                except Class.DoesNotExist:
                    messages.error(request, 'Invalid class selected.')
                    user.delete()
                    return render(request, 'accounts/register.html', {'classes': classes})
            
            Profile.objects.create(user=user, role=role, class_assigned=class_obj)
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('accounts:login')
        except IntegrityError:
            messages.error(request, 'An error occurred during registration. Please try again.')
            return render(request, 'accounts/register.html', {'classes': classes})

    return render(request, 'accounts/register.html', {'classes': classes})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next') or request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('core:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('accounts:login')