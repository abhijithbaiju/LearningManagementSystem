from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count


def home(request):
    return render(request, 'core/home.html')


@login_required
def dashboard(request):
    # Choose dashboard template based on user profile role if available
    profile = getattr(request.user, 'profile', None)
    if profile and profile.role == 'teacher':
        template = 'core/teacher_dashboard.html'
    else:
        template = 'core/student_dashboard.html'

    # Provide notes context if Note model exists
    try:
        from courses.models import Note, Comment
        from accounts.models import Class
        
        if request.user.is_authenticated and getattr(profile, 'role', None) == 'teacher':
            # Teachers see notes from their class only
            notes = Note.objects.filter(upload_by=request.user)
            # Calculate total comments on all notes
            total_comments = Comment.objects.filter(note__upload_by=request.user).count()
        elif request.user.is_authenticated and getattr(profile, 'role', None) == 'student':
            # Students see notes from their class only
            if profile.class_assigned:
                notes = Note.objects.filter(subject__class_assigned=profile.class_assigned)
            else:
                notes = Note.objects.none()
            total_comments = 0
        else:
            notes = Note.objects.all()
            total_comments = 0
    except Exception:
        notes = []
        total_comments = 0

    return render(request, template, {'notes': notes, 'total_comments': total_comments})