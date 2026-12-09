import csv
from functools import reduce
from operator import or_

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import format_html

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


def login_view(request):
    if request.user.is_authenticated:
        return redirect('student_list')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        next_url = request.POST.get('next') or request.GET.get('next')
        return redirect(next_url if next_url and next_url.startswith('/') and not next_url.startswith('//') else 'student_list')
    return render(request, 'registration/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return render(request, 'registration/logout_confirm.html')


def filtered_students(request):
    """Apply the directory's supported filters to a student queryset."""
    students = Student.objects.all()
    search_query = request.GET.get('search', '').strip()
    course_filter = request.GET.get('course', '').strip()
    year_filter = request.GET.get('year', '').strip()
    if search_query:
        search_fields = ('student_id', 'first_name', 'last_name', 'email', 'course')
        students = students.filter(reduce(or_, (Q(**{f'{field}__icontains': search_query}) for field in search_fields)))
    if course_filter:
        students = students.filter(course__iexact=course_filter)
    if year_filter.isdigit() and int(year_filter) in dict(Student.YEAR_LEVEL_CHOICES):
        students = students.filter(year_level=int(year_filter))
    return students.order_by('last_name', 'first_name', 'student_id')


@login_required
def student_list(request):
    search_query = request.GET.get('search', '').strip()
    course_filter = request.GET.get('course', '').strip()
    year_filter = request.GET.get('year', '').strip()

    students = filtered_students(request)
    courses = Student.objects.order_by('course').values_list('course', flat=True).distinct()
    course_count = Student.objects.values('course').distinct().count()
    return render(request, 'students/student_list.html', {
        'students': students,
        'search_query': search_query,
        'course_filter': course_filter,
        'year_filter': year_filter,
        'courses': courses,
        'course_count': course_count,
        'total_students': Student.objects.count(),
        'filtered_count': students.count(),
        'year_choices': Student.YEAR_LEVEL_CHOICES,
    })


@login_required
def student_export(request):
    """Download the currently filtered student directory as a CSV file."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'
    response.write('\ufeff')  # Excel-friendly UTF-8 BOM.
    writer = csv.writer(response)
    writer.writerow(['Student ID', 'First name', 'Last name', 'Email', 'Course', 'Year level'])
    students = filtered_students(request)
    for student in students:
        writer.writerow([
            student.student_id, student.first_name, student.last_name,
            student.email, student.course, student.get_year_level_display(),
        ])
    return response


@login_required
def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        student = form.save()
        messages.success(request, format_html('Student <strong>{}</strong> was added.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add student', 'student': None})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit student', 'student': student})


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, format_html('Student <strong>{}</strong> was deleted.', name))
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


@login_required
def teacher_list(request):
    search_query = request.GET.get('search', '').strip()
    teachers = Teacher.objects.all()
    if search_query:
        teachers = teachers.filter(
            Q(teacher_id__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(department__icontains=search_query)
        )
    teachers = teachers.order_by('last_name', 'first_name', 'teacher_id')
    return render(request, 'students/teacher_list.html', {
        'teachers': teachers,
        'search_query': search_query,
        'total_teachers': Teacher.objects.count(),
        'filtered_count': teachers.count(),
        'department_count': Teacher.objects.values('department').distinct().count(),
    })


@login_required
def teacher_create(request):
    form = TeacherForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        teacher = form.save()
        messages.success(request, format_html('Teacher <strong>{}</strong> was added.', teacher.get_full_name()))
        return redirect('teacher_list')
    return render(request, 'students/teacher_form.html', {'form': form, 'title': 'Add teacher', 'teacher': None})


@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    form = TeacherForm(request.POST or None, instance=teacher)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', teacher.get_full_name()))
        return redirect('teacher_list')
    return render(request, 'students/teacher_form.html', {'form': form, 'title': 'Edit teacher', 'teacher': teacher})


@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        name = teacher.get_full_name()
        teacher.delete()
        messages.success(request, format_html('Teacher <strong>{}</strong> was deleted.', name))
        return redirect('teacher_list')
    return render(request, 'students/teacher_confirm_delete.html', {'teacher': teacher})
