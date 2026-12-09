from django.contrib import admin

from .models import Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_id',
        'first_name',
        'last_name',
        'email',
        'course',
        'year_level',
    )
    list_display_links = ('student_id', 'first_name', 'last_name')

    search_fields = (
        'student_id',
        'first_name',
        'last_name',
        'email',
        'course',
    )

    list_filter = ('course', 'year_level')
    ordering = ('last_name', 'first_name')
    list_per_page = 25


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_id', 'first_name', 'last_name', 'email', 'department')
    search_fields = ('teacher_id', 'first_name', 'last_name', 'email', 'department')
    list_filter = ('department',)
    ordering = ('last_name', 'first_name')
    list_per_page = 25
