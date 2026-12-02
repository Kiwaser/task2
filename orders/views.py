from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, DoneForm, InProgressForm, OrderForm
from .models import Category, Order


def superadmin_required(view):
    """Доступ только администратору."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.is_superuser:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def filter_by_status(request, queryset):
    status = request.GET.get('status', '')
    if status in dict(Order.STATUS_CHOICES):
        return queryset.filter(status=status), status
    return queryset, ''



def index(request):
    done_orders = Order.objects.filter(status=Order.DONE).select_related('category')[:4]
    in_progress_count = Order.objects.filter(status=Order.IN_PROGRESS).count()
    return render(request, 'orders/index.html', {
        'done_orders': done_orders,
        'in_progress_count': in_progress_count,
    })


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).select_related('category')
    orders, status = filter_by_status(request, orders)
    return render(request, 'orders/profile.html', {
        'orders': orders,
        'current_status': status,
        'statuses': Order.STATUS_CHOICES,
    })


@login_required
def order_create(request):
    if request.method == 'POST':
        form = OrderForm(request.POST, request.FILES)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            messages.success(request, 'Заявка создана.')
            return redirect('profile')
    else:
        form = OrderForm()
    return render(request, 'orders/order_form.html', {'form': form})


@login_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status != Order.NEW:
        messages.error(request, 'Нельзя удалить заявку, которую уже приняли в работу или выполнили.')
        return redirect('profile')
    if request.method == 'POST':
        order.image.delete(save=False)
        order.delete()
        messages.success(request, 'Заявка удалена.')
        return redirect('profile')
    return render(request, 'orders/confirm_delete.html', {
        'title': 'Удаление заявки',
        'message': f'Вы действительно хотите удалить заявку «{order.title}»?',
        'cancel_url': 'profile',
    })


@superadmin_required
def admin_panel(request):
    orders = Order.objects.select_related('category', 'user')
    orders, status = filter_by_status(request, orders)
    return render(request, 'orders/admin_panel.html', {
        'orders': orders,
        'current_status': status,
        'statuses': Order.STATUS_CHOICES,
    })


@superadmin_required
def admin_order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related('category', 'user'), pk=pk)
    progress_form = InProgressForm(prefix='progress')
    done_form = DoneForm(prefix='done')

    if request.method == 'POST':
        if order.status != Order.NEW:
            messages.error(request, 'Сменить статус можно только у заявки со статусом «Новая».')
            return redirect('admin_order_detail', pk=order.pk)

        action = request.POST.get('action')
        if action == 'progress':
            progress_form = InProgressForm(request.POST, prefix='progress')
            if progress_form.is_valid():
                order.status = Order.IN_PROGRESS
                order.comment = progress_form.cleaned_data['comment']
                order.save()
                messages.success(request, 'Заявка принята в работу.')
                return redirect('admin_panel')
        elif action == 'done':
            done_form = DoneForm(request.POST, request.FILES, prefix='done')
            if done_form.is_valid():
                order.status = Order.DONE
                order.design_image = done_form.cleaned_data['design_image']
                order.save()
                messages.success(request, 'Заявка выполнена.')
                return redirect('admin_panel')

    return render(request, 'orders/admin_order_detail.html', {
        'order': order,
        'progress_form': progress_form,
        'done_form': done_form,
    })


@superadmin_required
def admin_categories(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Категория добавлена.')
            return redirect('admin_categories')
    else:
        form = CategoryForm()
    categories = Category.objects.all()
    return render(request, 'orders/admin_categories.html', {'form': form, 'categories': categories})


@superadmin_required
def admin_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    count = category.orders.count()
    if request.method == 'POST':
        category.delete()  # заявки категории удаляются каскадно
        messages.success(request, 'Категория и все её заявки удалены.')
        return redirect('admin_categories')
    return render(request, 'orders/confirm_delete.html', {
        'title': 'Удаление категории',
        'message': f'Удалить категорию «{category.name}»? Вместе с ней будут удалены все заявки '
                   f'этой категории (сейчас: {count}).',
        'cancel_url': 'admin_categories',
    })
