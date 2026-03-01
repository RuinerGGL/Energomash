from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
import openpyxl
from datetime import datetime

from .models import Task, Profile
from .forms import LoginForm, TaskForm, TaskEditForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('task_list')
    else:
        form = LoginForm()
    return render(request, 'tasks/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def task_list(request):
    tasks = Task.objects.all()
    user_group = None
    
    if hasattr(request.user, 'profile') and request.user.profile.group:
        user_group = request.user.profile.group
    
    if not request.user.is_staff:
        if user_group:
            tasks = tasks.filter(Q(group=user_group) | Q(executor=request.user)).distinct()
        else:
            tasks = tasks.filter(Q(author=request.user) | Q(executor=request.user))
    
    # Фильтрация
    title = request.GET.get('title', '')
    status = request.GET.get('status', '')
    executor_id = request.GET.get('executor', '')
    
    if title:
        tasks = tasks.filter(title__icontains=title)
    if status:
        tasks = tasks.filter(status=status)
    if executor_id:
        tasks = tasks.filter(executor_id=executor_id)
    
    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'user_group': user_group,
        'filter_title': title,
        'filter_status': status,
        'filter_executor': executor_id
    })

@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    return render(request, 'tasks/task_detail.html', {'task': task})

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.author = request.user
            task.save()
            return redirect('task_detail', task_id=task.id)
    else:
        form = TaskForm()
    return render(request, 'tasks/task_create.html', {'form': form})

@login_required
def task_edit(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
    if not (request.user.is_staff or request.user == task.author or request.user == task.executor):
        return redirect('task_detail', task_id=task.id)
    
    if request.method == 'POST':
        form = TaskEditForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task_detail', task_id=task.id)
    else:
        form = TaskEditForm(instance=task)
    return render(request, 'tasks/task_edit.html', {'form': form, 'task': task})

@login_required
def task_export(request):
    tasks = Task.objects.all()
    
    # Применяем фильтры
    title = request.GET.get('title', '')
    status = request.GET.get('status', '')
    executor_id = request.GET.get('executor', '')
    
    if title:
        tasks = tasks.filter(title__icontains=title)
    if status:
        tasks = tasks.filter(status=status)
    if executor_id:
        tasks = tasks.filter(executor_id=executor_id)
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Задачи"
    
    headers = ['ID', 'Заголовок', 'Статус', 'Приоритет', 'Автор', 'Исполнитель', 'Группа', 'Дата']
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)
    
    for row, task in enumerate(tasks, 2):
        ws.cell(row=row, column=1, value=task.id)
        ws.cell(row=row, column=2, value=task.title)
        ws.cell(row=row, column=3, value=task.get_status_display())
        ws.cell(row=row, column=4, value=task.get_priority_display())
        ws.cell(row=row, column=5, value=task.author.username)
        ws.cell(row=row, column=6, value=task.executor.username if task.executor else 'Не назначен')
        ws.cell(row=row, column=7, value=task.group.get_name_display() if task.group else 'Не указана')
        ws.cell(row=row, column=8, value=task.created_at.strftime('%d.%m.%Y'))
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=tasks_{datetime.now().strftime("%Y%m%d")}.xlsx'
    wb.save(response)
    return response

@login_required
def task_delete(request, task_id):
    """Удаление задачи"""
    task = get_object_or_404(Task, id=task_id)
    
    # Проверка прав на удаление (админ или автор)
    if not (request.user.is_staff or request.user == task.author):
        messages.error(request, 'У вас нет прав для удаления этой задачи')
        return redirect('task_detail', task_id=task.id)
    
    if request.method == 'POST':
        task.delete()
        messages.success(request, f'Задача #{task_id} успешно удалена')
        return redirect('task_list')
    
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})