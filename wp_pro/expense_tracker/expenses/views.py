import json
from decimal import Decimal
from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.db.models import Sum, Q
from django.contrib import messages
from .models import Expense, Category


# ── Helper ──────────────────────────────────────────────────────────────────

def expense_to_dict(e):
    return {
        'id': e.id,
        'title': e.title,
        'amount': str(e.amount),
        'category_id': e.category_id,
        'category_name': e.category.name if e.category else 'Uncategorized',
        'category_icon': e.category.icon if e.category else '💰',
        'category_color': e.category.color if e.category else '#6366f1',
        'date': str(e.date),
        'description': e.description,
    }


# ── Auth ─────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserCreationForm()
    return render(request, 'expenses/register.html', {'form': form})


# ── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    categories = Category.objects.all()
    today = date.today()
    month_start = today.replace(day=1)

    monthly_total = Expense.objects.filter(
        user=request.user, date__gte=month_start
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_all = Expense.objects.filter(
        user=request.user
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    recent = Expense.objects.filter(user=request.user).select_related('category')[:5]

    return render(request, 'expenses/dashboard.html', {
        'categories': categories,
        'monthly_total': monthly_total,
        'total_all': total_all,
        'recent_expenses': recent,
        'today': today.isoformat(),
    })


# ── REST API ─────────────────────────────────────────────────────────────────

@login_required
def api_expenses(request):
    """
    GET  /api/expenses/          – list (with optional ?search=&category=&month=)
    POST /api/expenses/          – create
    """
    if request.method == 'GET':
        qs = Expense.objects.filter(user=request.user).select_related('category')

        search = request.GET.get('search', '').strip()
        category_id = request.GET.get('category', '').strip()
        month = request.GET.get('month', '').strip()   # YYYY-MM

        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        if category_id:
            qs = qs.filter(category_id=category_id)
        if month:
            try:
                year, mo = month.split('-')
                qs = qs.filter(date__year=int(year), date__month=int(mo))
            except ValueError:
                pass

        data = [expense_to_dict(e) for e in qs]
        return JsonResponse({'status': 'ok', 'expenses': data})

    elif request.method == 'POST':
        try:
            body = json.loads(request.body)
            expense = Expense.objects.create(
                user=request.user,
                title=body['title'],
                amount=Decimal(str(body['amount'])),
                category_id=body.get('category_id') or None,
                date=body['date'],
                description=body.get('description', ''),
            )
            return JsonResponse({'status': 'ok', 'expense': expense_to_dict(expense)}, status=201)
        except (KeyError, ValueError) as exc:
            return JsonResponse({'status': 'error', 'message': str(exc)}, status=400)

    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)


@login_required
def api_expense_detail(request, pk):
    """
    GET    /api/expenses/<pk>/  – retrieve
    PUT    /api/expenses/<pk>/  – update
    DELETE /api/expenses/<pk>/  – delete
    """
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'GET':
        return JsonResponse({'status': 'ok', 'expense': expense_to_dict(expense)})

    elif request.method in ('PUT', 'PATCH'):
        try:
            body = json.loads(request.body)
            expense.title = body.get('title', expense.title)
            expense.amount = Decimal(str(body.get('amount', expense.amount)))
            expense.category_id = body.get('category_id') or expense.category_id
            expense.date = body.get('date', expense.date)
            expense.description = body.get('description', expense.description)
            expense.save()
            return JsonResponse({'status': 'ok', 'expense': expense_to_dict(expense)})
        except (ValueError, KeyError) as exc:
            return JsonResponse({'status': 'error', 'message': str(exc)}, status=400)

    elif request.method == 'DELETE':
        expense.delete()
        return JsonResponse({'status': 'ok', 'message': 'Deleted'})

    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)


@login_required
def api_summary(request):
    """
    GET /api/summary/  – monthly totals + per-category breakdown for charts
    """
    today = date.today()
    months = []
    for i in range(5, -1, -1):
        # go back i months
        first = (today.replace(day=1) - timedelta(days=i * 28)).replace(day=1)
        label = first.strftime('%b %Y')
        total = Expense.objects.filter(
            user=request.user,
            date__year=first.year,
            date__month=first.month,
        ).aggregate(t=Sum('amount'))['t'] or 0
        months.append({'label': label, 'total': float(total)})

    # Category breakdown for current month
    month_start = today.replace(day=1)
    cat_data = (
        Expense.objects
        .filter(user=request.user, date__gte=month_start)
        .values('category__name', 'category__color', 'category__icon')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    categories = [
        {
            'name': r['category__name'] or 'Uncategorized',
            'color': r['category__color'] or '#6366f1',
            'icon': r['category__icon'] or '💰',
            'total': float(r['total']),
        }
        for r in cat_data
    ]

    return JsonResponse({'status': 'ok', 'months': months, 'categories': categories})


@login_required
def api_categories(request):
    cats = list(Category.objects.values('id', 'name', 'icon', 'color'))
    return JsonResponse({'status': 'ok', 'categories': cats})
