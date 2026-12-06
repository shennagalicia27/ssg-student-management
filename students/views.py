import csv
from functools import reduce
from operator import or_

from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import format_html

from .forms import StudentForm
from .models import Student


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


def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        student = form.save()
        messages.success(request, format_html('Student <strong>{}</strong> was added.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add student', 'student': None})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, format_html('Changes to <strong>{}</strong> were saved.', student.get_full_name()))
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit student', 'student': student})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, format_html('Student <strong>{}</strong> was deleted.', name))
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})
