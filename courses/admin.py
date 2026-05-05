from django.contrib import admin
from .models import Note, Subject, Comment


# Register your models here.

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ('created_at', 'replied_at')


class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'upload_by', 'uploaded_at')
    list_filter = ('subject__class_assigned', 'subject', 'uploaded_at')
    search_fields = ('title', 'subject__name')
    inlines = [CommentInline]


class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'class_assigned', 'created_at')
    list_filter = ('class_assigned',)
    search_fields = ('name',)


admin.site.register(Note, NoteAdmin)
admin.site.register(Subject, SubjectAdmin)
admin.site.register(Comment)
