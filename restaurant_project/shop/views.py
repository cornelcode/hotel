from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView
from django.contrib import messages
from django.urls import reverse
from .models import Meal, Category, Order, OrderItem, Payment, Review
from .forms import CheckoutForm, PaymentForm, ReviewForm, UserRegisterForm
from .utils import add_to_cart, remove_from_cart, update_cart, cart_items, clear_cart
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.core.mail import send_mail
from decimal import Decimal

@login_required
def my_orders_view(request):
    orders = request.user.orders.all().order_by('-timestamp')
    return render(request, 'shop/my_orders.html', {'orders': orders})


class HomeView(TemplateView):
    template_name = 'shop/home.html'
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['featured'] = Meal.objects.filter(featured=True)[:6]
        return ctx

class MenuView(ListView):
    template_name = 'shop/menu.html'
    context_object_name = 'meals'
    paginate_by = 12

    def get_queryset(self):
        qs = Meal.objects.all().select_related('category')
        q = self.request.GET.get('q')
        cat = self.request.GET.get('category')
        if q:
            qs = qs.filter(name__icontains=q) | qs.filter(description__icontains=q)
        if cat:
            qs = qs.filter(category__name__iexact=cat)
        return qs

def add_cart_view(request, meal_id):
    add_to_cart(request.session, meal_id, qty=int(request.POST.get('qty',1)))
    messages.success(request, 'Added to cart')
    return redirect('shop:cart')

def cart_view(request):
    items, total = cart_items(request.session)
    return render(request, 'shop/cart.html', {'items': items, 'total': total})

def cart_update_view(request):
    if request.method == 'POST':
        for key, val in request.POST.items():
            if key.startswith('qty_'):
                meal_id = key.split('_',1)[1]
                update_cart(request.session, meal_id, int(val))
    return redirect('shop:cart')

def cart_remove_view(request, meal_id):
    remove_from_cart(request.session, meal_id)
    return redirect('shop:cart')

class CheckoutView(View):
    def get(self, request):
        items, total = cart_items(request.session)
        if not items:
            messages.info(request, "Your cart is empty.")
            return redirect('shop:menu')
        form = CheckoutForm()
        return render(request, 'shop/checkout.html', {'form': form, 'items': items, 'total': total})

    def post(self, request):
        form = CheckoutForm(request.POST)
        items, total = cart_items(request.session)
        if form.is_valid() and items:
            order = form.save(commit=False)
            order.total_price = total
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            # create order items
            for it in items:
                OrderItem.objects.create(
                    order=order,
                    meal=it['meal'],
                    quantity=it['quantity'],
                    price=it['price']
                )
            request.session['current_order_id'] = order.id
            return redirect('shop:payment')
        return render(request, 'shop/checkout.html', {'form': form, 'items': items, 'total': total})

class PaymentView(View):
    def get(self, request):
        order_id = request.session.get('current_order_id')
        order = get_object_or_404(Order, id=order_id)
        form = PaymentForm()
        return render(request, 'shop/payment.html', {'order':order, 'form':form})

    def post(self, request):
        order_id = request.session.get('current_order_id')
        order = get_object_or_404(Order, id=order_id)
        form = PaymentForm(request.POST)
        if form.is_valid():
            method = form.cleaned_data['method']
            # Simulate payment success
            payment = Payment.objects.create(
                order=order,
                method=method,
                amount=order.total_price,
                status='paid'  # simulate success
            )
            order.status = 'completed'
            order.save()
            # send email confirmation
            send_mail(
                subject=f'Order Confirmation #{order.id}',
                message=f'Thank you {order.name}! Your order #{order.id} has been received.',
                from_email=None,
                recipient_list=[order.email]
            )
            clear_cart(request.session)
            return redirect('shop:order_confirmation')
        return render(request, 'shop/payment.html', {'order':order, 'form':form})

class OrderConfirmationView(TemplateView):
    template_name = 'shop/order_confirmation.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        order_id = self.request.session.get('current_order_id')
        if order_id:
            ctx['order'] = Order.objects.filter(id=order_id).first()
        return ctx

# Reviews
def meal_detail(request, pk):
    meal = get_object_or_404(Meal, pk=pk)
    review_form = ReviewForm()
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            rv = review_form.save(commit=False)
            rv.meal = meal
            rv.user = request.user
            rv.save()
            return redirect('shop:meal_detail', pk=pk)
    reviews = meal.reviews.all().order_by('-created_at')
    return render(request, 'shop/meal_detail.html', {'meal': meal, 'reviews': reviews, 'review_form': review_form})

# Auth: register
def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('shop:menu')
    else:
        form = UserRegisterForm()
    return render(request, 'shop/register.html', {'form': form})
