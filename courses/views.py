from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Note, Subject, Comment
from accounts.models import Profile
import os


@login_required
def upload(request):
	try:
		profile = Profile.objects.get(user=request.user)
	except Profile.DoesNotExist:
		messages.error(request, 'Your profile is incomplete. Please contact administrator.')
		return redirect('core:dashboard')
	
	# Only teachers can upload
	if profile.role != 'teacher':
		messages.error(request, 'Only teachers can upload notes.')
		return redirect('core:dashboard')
	
	# Check if teacher has a class assigned
	if not profile.class_assigned:
		messages.error(request, 'Your profile is missing a class assignment. Please contact administrator.')
		return redirect('core:dashboard')
	
	if request.method == 'POST':
		title = request.POST.get('title')
		subject_id = request.POST.get('subject')
		f = request.FILES.get('file')
		
		if title and subject_id and f:
			try:
				subject = Subject.objects.get(id=subject_id, class_assigned=profile.class_assigned)
				Note.objects.create(title=title, file=f, upload_by=request.user, subject=subject)
				messages.success(request, 'Note uploaded successfully.')
				return redirect('core:dashboard')
			except Subject.DoesNotExist:
				messages.error(request, 'Invalid subject selected.')
		else:
			messages.error(request, 'Please fill in all required fields.')
	
	# Get subjects for teacher's class
	subjects = Subject.objects.filter(class_assigned=profile.class_assigned).order_by('name')
	return render(request, 'courses/upload_note.html', {'subjects': subjects})


@login_required
def view_note(request, note_id):
	note = get_object_or_404(Note, id=note_id)
	try:
		profile = Profile.objects.get(user=request.user)
	except Profile.DoesNotExist:
		messages.error(request, 'Your profile is incomplete.')
		return redirect('core:dashboard')
	
	# Check if student's class matches note's subject's class
	if profile.role == 'student':
		if not profile.class_assigned or not note.subject or profile.class_assigned != note.subject.class_assigned:
			messages.error(request, 'You do not have access to this note.')
			return redirect('core:dashboard')
	
	if os.path.exists(note.file.path):
		return FileResponse(open(note.file.path, 'rb'), as_attachment=False)
	else:
		messages.error(request, 'File not found.')
		return redirect('core:dashboard')


@login_required
def download_note(request, note_id):
	note = get_object_or_404(Note, id=note_id)
	try:
		profile = Profile.objects.get(user=request.user)
	except Profile.DoesNotExist:
		messages.error(request, 'Your profile is incomplete.')
		return redirect('core:dashboard')
	
	# Check if student's class matches note's subject's class
	if profile.role == 'student':
		if not profile.class_assigned or not note.subject or profile.class_assigned != note.subject.class_assigned:
			messages.error(request, 'You do not have access to this note.')
			return redirect('core:dashboard')
	
	if os.path.exists(note.file.path):
		return FileResponse(open(note.file.path, 'rb'), as_attachment=True, filename=note.file.name.split('/')[-1])
	else:
		messages.error(request, 'File not found.')
		return redirect('core:dashboard')


@login_required
def delete_note(request, note_id):
	note = get_object_or_404(Note, id=note_id)
	
	# Check if user is the owner of the note
	if note.upload_by != request.user:
		messages.error(request, 'You do not have permission to delete this note.')
		return redirect('core:dashboard')
	
	if request.method == 'POST':
		# Delete the file from filesystem
		if note.file and os.path.exists(note.file.path):
			os.remove(note.file.path)
		# Delete the note object from database
		note.delete()
		messages.success(request, 'Note deleted successfully.')
		return redirect('core:dashboard')
	
	return render(request, 'courses/confirm_delete.html', {'note': note})


@login_required
def note_detail(request, note_id):
	note = get_object_or_404(Note, id=note_id)
	try:
		profile = Profile.objects.get(user=request.user)
	except Profile.DoesNotExist:
		messages.error(request, 'Your profile is incomplete. Please contact administrator.')
		return redirect('core:dashboard')
	
	# Check if student's class matches note's subject's class
	if profile.role == 'student':
		if not profile.class_assigned or not note.subject or profile.class_assigned != note.subject.class_assigned:
			messages.error(request, 'You do not have access to this note.')
			return redirect('core:dashboard')
	
	comments = note.comments.all()
	
	if request.method == 'POST':
		if profile.role != 'student':
			messages.error(request, 'Only students can post comments.')
			return redirect('courses:note_detail', note_id=note_id)
		
		comment_text = request.POST.get('comment')
		if comment_text:
			Comment.objects.create(note=note, student=request.user, text=comment_text)
			messages.success(request, 'Comment posted successfully.')
			return redirect('courses:note_detail', note_id=note_id)
	
	return render(request, 'courses/note_detail.html', {'note': note, 'comments': comments})


@login_required
@require_POST
def reply_comment(request, comment_id):
	comment = get_object_or_404(Comment, id=comment_id)
	
	# Only the note's teacher can reply
	if comment.note.upload_by != request.user:
		messages.error(request, 'You do not have permission to reply to this comment.')
		return redirect('courses:note_detail', note_id=comment.note.id)
	
	reply_text = request.POST.get('reply')
	if reply_text:
		comment.reply = reply_text
		comment.replied_at = timezone.now()
		comment.save()
		messages.success(request, 'Reply posted successfully.')
	
	return redirect('courses:note_detail', note_id=comment.note.id)

