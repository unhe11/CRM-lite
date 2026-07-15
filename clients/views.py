from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Request, Client, Comment
from .forms import CommentForm, RequestForm, ClientForm


@login_required
def request_list(request):
    """Список заявок с фильтрацией"""
    # Получаем все заявки
    requests_qs = Request.objects.select_related('client', 'employee').all()

    # Фильтр по правам доступа
    if not request.user.is_superuser:
        requests_qs = requests_qs.filter(employee=request.user)

    # Фильтр по статусу (исправлено)
    status_filter = request.GET.get('status')
    print(f"Статус из GET: {status_filter}")  # Для отладки
    if status_filter and status_filter != '':
        requests_qs = requests_qs.filter(status=status_filter)
        print(f"Отфильтровано по статусу: {status_filter}")

    # Поиск без учета регистра (исправлено)
    search_query = request.GET.get('q', '').strip()
    print(f"Поисковый запрос: {search_query}")  # Для отладки
    if search_query:
        search_query_lower = search_query.lower()
        search_query_upper = search_query.upper()
        search_query_title = search_query.title()

        requests_qs = requests_qs.filter(
            Q(title__icontains=search_query_lower) |
            Q(title__icontains=search_query_upper) |
            Q(title__icontains=search_query_title) |
            Q(client__full_name__icontains=search_query_lower) |
            Q(client__full_name__icontains=search_query_upper) |
            Q(client__full_name__icontains=search_query_title) |
            Q(client__phone__icontains=search_query_lower) |
            Q(client__phone__icontains=search_query_upper) |
            Q(client__phone__icontains=search_query_title)
        )
        print(f"Найдено заявок: {requests_qs.count()}")

    # Отладочная информация
    print(f"Всего заявок: {requests_qs.count()}")
    print(f"Статусы для отображения: {Request.STATUS_CHOICES}")

    context = {
        'requests': requests_qs,
        'statuses': Request.STATUS_CHOICES,  # <-- ВАЖНО: передаем статусы
        'current_status': status_filter,
        'search_query': search_query,
    }
    return render(request, 'clients/request_list.html', context)


@login_required
def request_detail(request, pk):
    """Детальная страница заявки"""
    try:
        request_obj = get_object_or_404(Request, id=pk)
        comments = request_obj.comments.all()

        if request.method == 'POST':
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.author = request.user
                comment.request = request_obj
                comment.save()
                messages.success(request, '💬 Комментарий успешно добавлен')
                return redirect('clients:request_detail', pk=request_obj.id)
        else:
            form = CommentForm()

        return render(request, 'clients/request_detail.html', {
            'request_obj': request_obj,
            'comments': comments,
            'form': form,
            'statuses': Request.STATUS_CHOICES,
        })

    except Request.DoesNotExist:
        messages.error(request, '❌ Заявка не найдена')
        return redirect('clients:request_list')


@login_required
def request_create(request):
    """Создание новой заявки с возможностью добавить клиента"""

    # AJAX запрос на создание клиента
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        client_form = ClientForm(request.POST)
        if client_form.is_valid():
            client = client_form.save()
            return JsonResponse({
                'success': True,
                'client_id': client.id,
                'client_name': client.full_name,
                'client_phone': client.phone
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': client_form.errors
            })

    # Обычный POST запрос на создание заявки
    if request.method == 'POST':
        form = RequestForm(request.POST)
        if form.is_valid():
            new_request = form.save(commit=False)
            if not new_request.employee:
                new_request.employee = request.user
            new_request.save()
            messages.success(request, f'✅ Заявка #{new_request.id} успешно создана')
            return redirect('clients:request_detail', pk=new_request.id)
        else:
            messages.error(request, '❌ Пожалуйста, исправьте ошибки в форме')
    else:
        form = RequestForm()

    client_form = ClientForm()
    return render(request, 'clients/request_form.html', {
        'form': form,
        'client_form': client_form,
    })


@login_required
def change_status(request, pk):
    """Изменение статуса заявки"""
    try:
        request_obj = get_object_or_404(Request, id=pk)

        if request.method == 'POST':
            new_status = request.POST.get('status')
            valid_statuses = dict(Request.STATUS_CHOICES)

            if new_status in valid_statuses:
                old_status = request_obj.status
                request_obj.status = new_status
                request_obj.save()

                # Добавляем комментарий об изменении статуса
                Comment.objects.create(
                    request=request_obj,
                    author=request.user,
                    text=f'Изменил статус с "{dict(Request.STATUS_CHOICES)[old_status]}" на "{dict(Request.STATUS_CHOICES)[new_status]}"'
                )

                messages.success(
                    request,
                    f'🔄 Статус заявки #{request_obj.id} изменен на "{request_obj.get_status_display()}"'
                )
            else:
                messages.error(request, f'❌ Неверный статус: "{new_status}"')

        return redirect('clients:request_detail', pk=request_obj.id)

    except Request.DoesNotExist:
        messages.error(request, '❌ Заявка не найдена')
        return redirect('clients:request_list')


@login_required
def request_edit(request, pk):
    """Редактирование заявки"""
    try:
        request_obj = get_object_or_404(Request, id=pk)

        if request.user != request_obj.employee and not request.user.is_superuser:
            messages.error(request, '⛔ У вас нет прав на редактирование этой заявки')
            return redirect('clients:request_list')

        if request.method == 'POST':
            form = RequestForm(request.POST, instance=request_obj)
            if form.is_valid():
                form.save()
                messages.success(request, f'✏️ Заявка #{request_obj.id} успешно обновлена')
                return redirect('clients:request_detail', pk=request_obj.id)
        else:
            form = RequestForm(instance=request_obj)

        return render(request, 'clients/request_form.html', {'form': form, 'edit_mode': True})

    except Request.DoesNotExist:
        messages.error(request, '❌ Заявка не найдена')
        return redirect('clients:request_list')


@login_required
def request_delete(request, pk):
    """Удаление заявки"""
    try:
        request_obj = get_object_or_404(Request, id=pk)

        if request.user != request_obj.employee and not request.user.is_superuser:
            messages.error(request, '⛔ У вас нет прав на удаление этой заявки')
            return redirect('clients:request_list')

        if request.method == 'POST':
            request_id = request_obj.id
            request_obj.delete()
            messages.success(request, f'🗑️ Заявка #{request_id} успешно удалена')
            return redirect('clients:request_list')

        return render(request, 'clients/request_confirm_delete.html', {'request_obj': request_obj})

    except Request.DoesNotExist:
        messages.error(request, '❌ Заявка не найдена')
        return redirect('clients:request_list')

from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib import messages

def custom_logout(request):
    """Своя страница выхода"""
    logout(request)  # Выход из системы
    messages.success(request, '👋 Вы успешно вышли из системы')
    return render(request, 'registration/logged_out.html')  # Показываем шаблон