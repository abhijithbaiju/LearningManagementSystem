from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('upload/', views.upload, name='upload'),
    path('view/<int:note_id>/', views.view_note, name='view'),
    path('download/<int:note_id>/', views.download_note, name='download'),
    path('delete/<int:note_id>/', views.delete_note, name='delete'),
    path('note/<int:note_id>/', views.note_detail, name='note_detail'),
    path('comment/<int:comment_id>/reply/', views.reply_comment, name='reply_comment'),
    path('', views.upload, name='index'),  # Default to upload view for /courses/
    path('index/', views.upload, name='index'),  # Explicit index path
    path('upload_note/', views.upload, name='upload_note'),  # Alternative upload path
    path('notes/', views.upload, name='notes'),  # List notes (could be implemented later)
    path('notes/upload/', views.upload, name='notes_upload'),  # Upload note under notes path
]
