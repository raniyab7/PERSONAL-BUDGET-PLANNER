from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.utils import timezone

from .models import Transaction


def dashboard(request):

    transactions = Transaction.objects.all().order_by('-date')

    # Total Income
    total_income = (
        Transaction.objects
        .filter(transaction_type='income')
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    # Total Expenses
    total_expenses = (
        Transaction.objects
        .filter(transaction_type='expense')
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    # Total Balance
    total_balance = total_income - total_expenses

    # Current Month Expenses
    today = timezone.now().date()

    monthly_expenses = (
        Transaction.objects
        .filter(
            transaction_type='expense',
            date__year=today.year,
            date__month=today.month
        )
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    context = {
        'transactions': transactions,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_balance': total_balance,
        'monthly_expenses': monthly_expenses,
    }

    return render(
        request,
        'budget/dashboard.html',
        context
    )


def add_transaction(request):

    if request.method == 'POST':

        date = request.POST.get('date')
        description = request.POST.get('description')
        transaction_type = request.POST.get('transaction_type')
        amount = request.POST.get('amount')

        Transaction.objects.create(
            date=date,
            description=description,
            transaction_type=transaction_type,
            amount=amount
        )

        return redirect('dashboard')

    return render(
        request,
        'budget/add_transaction.html'
    )


def edit_transaction(request, id):

    transaction = get_object_or_404(
        Transaction,
        id=id
    )

    if request.method == 'POST':

        transaction.date = request.POST.get('date')

        transaction.description = request.POST.get(
            'description'
        )

        transaction.transaction_type = request.POST.get(
            'transaction_type'
        )

        transaction.amount = request.POST.get(
            'amount'
        )

        transaction.save()

        return redirect('dashboard')

    return render(
        request,
        'budget/add_transaction.html',
        {
            'transaction': transaction
        }
    )


def delete_transaction(request, id):

    transaction = get_object_or_404(
        Transaction,
        id=id
    )

    if request.method == 'POST':
        transaction.delete()

    return redirect('dashboard')
