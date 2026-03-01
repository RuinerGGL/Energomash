from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.models import User
from datetime import datetime
import openpyxl
from docx import Document
from io import BytesIO

from .models import Contract, Profile, Group
from .forms import LoginForm, ContractForm, ContractEditForm

def login_view(request):
    """Авторизация пользователя"""
    if request.user.is_authenticated:
        return redirect('contract_list')
    
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('contract_list')
    else:
        form = LoginForm()
    
    return render(request, 'tasks/login.html', {'form': form})

@login_required
def logout_view(request):
    """Выход из системы"""
    logout(request)
    return redirect('login')

@login_required
def contract_list(request):
    """Список договоров с фильтрацией"""
    user = request.user
    contracts = Contract.objects.all()
    
    # Фильтрация по роли пользователя
    if not user.is_staff:
        if hasattr(user, 'profile') and user.profile.group:
            contracts = contracts.filter(
                Q(group=user.profile.group) | Q(executor=user)
            ).distinct()
        else:
            contracts = contracts.filter(
                Q(author=user) | Q(executor=user)
            )
    
    # Применяем фильтры из GET-запроса
    number = request.GET.get('number', '')
    status = request.GET.get('status', '')
    executor_id = request.GET.get('executor', '')
    
    if number:
        contracts = contracts.filter(contract_number__icontains=number)
    if status:
        contracts = contracts.filter(status=status)
    if executor_id:
        contracts = contracts.filter(executor_id=executor_id)
    
    # Для выпадающего списка исполнителей в фильтре
    users = User.objects.filter(is_active=True)
    
    return render(request, 'tasks/contract_list.html', {
        'contracts': contracts,
        'users': users,
        'filter_number': number,
        'filter_status': status,
        'filter_executor': executor_id
    })

@login_required
def contract_detail(request, contract_id):
    """Детальный просмотр договора"""
    contract = get_object_or_404(Contract, id=contract_id)
    return render(request, 'tasks/contract_detail.html', {'contract': contract})

@login_required
def contract_create(request):
    """Создание нового договора"""
    if request.method == 'POST':
        form = ContractForm(request.POST)
        if form.is_valid():
            contract = form.save(commit=False)
            contract.author = request.user
            contract.save()
            messages.success(request, f'Договор №{contract.contract_number} успешно создан')
            return redirect('contract_detail', contract_id=contract.id)
    else:
        form = ContractForm()
        # Предзаполняем группу пользователя
        if hasattr(request.user, 'profile') and request.user.profile.group:
            form.fields['group'].initial = request.user.profile.group
    
    return render(request, 'tasks/contract_create.html', {'form': form})

@login_required
def contract_edit(request, contract_id):
    """Редактирование договора"""
    contract = get_object_or_404(Contract, id=contract_id)
    
    # Проверка прав
    if not (request.user.is_staff or request.user == contract.author or request.user == contract.executor):
        messages.error(request, 'У вас нет прав для редактирования этого договора')
        return redirect('contract_detail', contract_id=contract.id)
    
    if request.method == 'POST':
        form = ContractEditForm(request.POST, instance=contract)
        if form.is_valid():
            form.save()
            messages.success(request, 'Изменения сохранены')
            return redirect('contract_detail', contract_id=contract.id)
    else:
        form = ContractEditForm(instance=contract)
    
    return render(request, 'tasks/contract_edit.html', {'form': form, 'contract': contract})

@login_required
def contract_delete(request, contract_id):
    """Удаление договора"""
    contract = get_object_or_404(Contract, id=contract_id)
    
    # Только админ или автор могут удалять
    if not (request.user.is_staff or request.user == contract.author):
        messages.error(request, 'У вас нет прав для удаления этого договора')
        return redirect('contract_detail', contract_id=contract.id)
    
    if request.method == 'POST':
        contract_number = contract.contract_number
        contract.delete()
        messages.success(request, f'Договор №{contract_number} удален')
        return redirect('contract_list')
    
    return render(request, 'tasks/contract_confirm_delete.html', {'contract': contract})

@login_required
def contract_print(request, contract_id):
    """Печать договора в Word"""
    contract = get_object_or_404(Contract, id=contract_id)
    
    # Создаем документ Word
    doc = Document()
    
    # Заголовок
    title = doc.add_heading('ДОГОВОР №', 0)
    title.add_run(f' {contract.contract_number}').bold = True
    
    # Дата
    doc.add_paragraph(f'г. Москва                                {contract.date_signed.strftime("%d.%m.%Y")}')
    doc.add_paragraph()
    
    # Название
    doc.add_heading('1. ПРЕДМЕТ ДОГОВОРА', level=1)
    doc.add_paragraph(contract.title)
    doc.add_paragraph()
    
    # Описание
    if contract.description:
        doc.add_heading('2. ОПИСАНИЕ', level=1)
        doc.add_paragraph(contract.description)
        doc.add_paragraph()
    
    # Стороны
    doc.add_heading('3. СТОРОНЫ', level=1)
    p = doc.add_paragraph()
    p.add_run('Заказчик: ').bold = True
    p.add_run('АО «НПО Энергомаш»')
    
    p = doc.add_paragraph()
    p.add_run('Исполнитель: ').bold = True
    p.add_run(f'{contract.contractor_name}')
    if contract.contractor_inn:
        p.add_run(f' (ИНН: {contract.contractor_inn})')
    doc.add_paragraph()
    
    # Сроки и сумма
    doc.add_heading('4. СРОКИ И СУММА', level=1)
    doc.add_paragraph(f'Дата начала: {contract.date_start.strftime("%d.%m.%Y")}')
    doc.add_paragraph(f'Дата окончания: {contract.date_end.strftime("%d.%m.%Y")}')
    if contract.amount:
        doc.add_paragraph(f'Сумма договора: {contract.amount:,.2f} руб.')
    doc.add_paragraph()
    
    # Ответственный
    doc.add_heading('5. ОТВЕТСТВЕННЫЙ', level=1)
    if contract.executor:
        doc.add_paragraph(f'Ответственный: {contract.executor.get_full_name() or contract.executor.username}')
    if contract.group:
        doc.add_paragraph(f'Отдел: {contract.group.get_name_display()}')
    
    # Подписи
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph('Заказчик:                         Исполнитель:')
    doc.add_paragraph('___________________              ___________________')
    doc.add_paragraph('(подпись)                         (подпись)')
    
    # Сохраняем в память
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    # Отправляем файл
    response = HttpResponse(buffer.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = f'attachment; filename=contract_{contract.contract_number}_{datetime.now().strftime("%Y%m%d")}.docx'
    
    return response

@login_required
def contract_export(request):
    """Экспорт договоров в Excel"""
    contracts = Contract.objects.all()
    
    # Применяем фильтры из GET-запроса
    number = request.GET.get('number', '')
    status = request.GET.get('status', '')
    executor_id = request.GET.get('executor', '')
    
    if number:
        contracts = contracts.filter(contract_number__icontains=number)
    if status:
        contracts = contracts.filter(status=status)
    if executor_id:
        contracts = contracts.filter(executor_id=executor_id)
    
    # Создаем Excel файл
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Договоры"
    
    # Заголовки
    headers = ['Номер', 'Название', 'Контрагент', 'Статус', 'Сумма', 'Дата начала', 'Дата окончания', 'Ответственный', 'Автор']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = openpyxl.styles.Font(bold=True)
    
    # Данные
    for row, contract in enumerate(contracts, 2):
        ws.cell(row=row, column=1, value=contract.contract_number)
        ws.cell(row=row, column=2, value=contract.title)
        ws.cell(row=row, column=3, value=contract.contractor_name)
        ws.cell(row=row, column=4, value=contract.get_status_display())
        ws.cell(row=row, column=5, value=float(contract.amount) if contract.amount else 0)
        ws.cell(row=row, column=6, value=contract.date_start.strftime('%d.%m.%Y'))
        ws.cell(row=row, column=7, value=contract.date_end.strftime('%d.%m.%Y'))
        ws.cell(row=row, column=8, value=contract.executor.username if contract.executor else 'Не назначен')
        ws.cell(row=row, column=9, value=contract.author.username)
    
    # Настраиваем ширину колонок
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Отправляем файл
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=contracts_{datetime.now().strftime("%Y%m%d_%H%M")}.xlsx'
    wb.save(response)
    
    return response