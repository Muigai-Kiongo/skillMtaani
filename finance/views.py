from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView
from django.db.models import Sum

from .models import Fee, Payment
from users.decorators import student_required


@login_required
@student_required
def fee_list(request):
    """View student's fees"""
    fees = Fee.objects.filter(student=request.user).select_related('course')
    
    # Calculate totals
    total_fees = fees.aggregate(total=Sum('total_fee'))['total'] or 0
    total_paid = fees.aggregate(paid=Sum('paid'))['paid'] or 0
    total_balance = total_fees - total_paid
    
    # Calculate payment percentage
    if total_fees > 0:
        payment_percentage = (total_paid / total_fees) * 100
    else:
        payment_percentage = 0
    
    context = {
        'object_list': fees,
        'total_fees': total_fees,
        'total_paid': total_paid,
        'total_balance': total_balance,
        'payment_percentage': payment_percentage,
    }
    return render(request, 'finance/fee_list.html', context)


class FeeListView(ListView):
    """List view for fees"""
    model = Fee
    template_name = 'finance/fee_list.html'
    context_object_name = 'object_list'
    
    def get_queryset(self):
        return Fee.objects.filter(student=self.request.user).select_related('course')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        fees = self.get_queryset()
        
        # Calculate totals
        total_fees = fees.aggregate(total=Sum('total_fee'))['total'] or 0
        total_paid = fees.aggregate(paid=Sum('paid'))['paid'] or 0
        total_balance = total_fees - total_paid
        
        # Calculate payment percentage
        if total_fees > 0:
            payment_percentage = (total_paid / total_fees) * 100
        else:
            payment_percentage = 0
        
        context['total_fees'] = total_fees
        context['total_paid'] = total_paid
        context['total_balance'] = total_balance
        context['payment_percentage'] = payment_percentage
        
        return context


@login_required
@student_required
def fee_detail(request, pk):
    """View fee details and payment history"""
    fee = get_object_or_404(Fee, pk=pk, student=request.user)
    payments = Payment.objects.filter(fee=fee).order_by('-payment_date')
    
    context = {
        'fee': fee,
        'payments': payments,
    }
    return render(request, 'finance/fee_detail.html', context)


@login_required
@student_required
def make_payment(request, pk):
    """Make a payment for a fee"""
    fee = get_object_or_404(Fee, pk=pk, student=request.user)
    
    if request.method == 'POST':
        amount = request.POST.get('amount')
        payment_method = request.POST.get('payment_method')
        
        try:
            amount = float(amount)
            
            if amount <= 0:
                messages.error(request, 'Invalid payment amount.')
                return redirect('fee_detail', pk=pk)
            
            if amount > fee.balance:
                messages.error(request, 'Payment amount exceeds balance.')
                return redirect('fee_detail', pk=pk)
            
            # Create payment
            payment = Payment.objects.create(
                fee=fee,
                amount=amount,
                payment_method=payment_method,
                status='pending'  # Will be updated after payment confirmation
            )
            
            messages.success(request, f'Payment of KES {amount:,.2f} initiated successfully!')
            return redirect('fee_detail', pk=pk)
            
        except ValueError:
            messages.error(request, 'Invalid payment amount.')
            return redirect('fee_detail', pk=pk)
    
    context = {
        'fee': fee,
    }
    return render(request, 'finance/make_payment.html', context)


@login_required
def payment_history(request):
    """View all payment history"""
    if request.user.is_student:
        payments = Payment.objects.filter(
            fee__student=request.user
        ).select_related('fee__course').order_by('-payment_date')
    else:
        payments = Payment.objects.none()
    
    context = {
        'payments': payments,
    }
    return render(request, 'finance/payment_history.html', context)


@login_required
@student_required
def download_receipt(request, payment_id):
    """Download payment receipt"""
    payment = get_object_or_404(
        Payment, 
        id=payment_id, 
        fee__student=request.user
    )
    
    # TODO: Generate PDF receipt
    messages.info(request, 'Receipt download feature coming soon!')
    return redirect('payment_history')