from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Plant, Category, Cart, CartItem, Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone


# Home page
@login_required
def homepage(request):
    categories = Category.objects.all()
    selected_category = request.GET.get('category')

    if selected_category:
        plants = Plant.objects.filter(category_id=selected_category)
    else:
        plants = Plant.objects.all()

    context = {
        'categories': categories,
        'plants': plants,
    }
    return render(request, 'base/homepage.html', context)


@login_required
def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    plants = Plant.objects.filter(category=category)
    return render(request, 'base/category_detail.html', {
        'category': category,
        'plants': plants,
    })


# Plant detail
@login_required
def plant_detail(request, plant_id):
    plant = get_object_or_404(Plant, pk=plant_id)
    return render(request, 'base/plant_detail.html', {'plant': plant})


# Signup
def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return redirect('signup')
        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return redirect('homepage')
    return render(request, 'base/signup.html')


# Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('homepage')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'base/login.html')


# Logout
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# Add to cart
@login_required
def add_to_cart(request, plant_id):
    plant = get_object_or_404(Plant, pk=plant_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, plant=plant)
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    messages.success(request, f"{plant.name} added to cart.")
    return redirect('cart')


# View cart
@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart)
    total = sum(item.quantity * item.plant.price for item in items)
    return render(request, 'base/cart.html', {'items': items, 'total': total})


# Place order (Cart or Buy Now)
@login_required
def place_order(request):
    if request.method == 'POST' and 'plant_id' in request.POST:
        # Handle Buy Now
        plant_id = request.POST.get('plant_id')
        plant = get_object_or_404(Plant, id=plant_id)
        order = Order.objects.create(user=request.user, total_price=plant.price, is_paid=True)
        OrderItem.objects.create(order=order, plant=plant, quantity=1, price=plant.price)
        messages.success(request, f"Order placed for {plant.name}")
        return redirect('order_summary', order_id=order.id)

    # Handle Cart checkout
    cart = get_object_or_404(Cart, user=request.user)
    items = CartItem.objects.filter(cart=cart)

    if not items:
        messages.warning(request, "Cart is empty")
        return redirect('homepage')

    total = 0
    for item in items:
        total += item.plant.price * item.quantity
    order = Order.objects.create(user=request.user, total_price=total, is_paid=True)

    for item in items:
        OrderItem.objects.create(
            order=order,
            plant=item.plant,
            quantity=item.quantity,
            price=item.plant.price*item.quantity
        )

    cart.items.all().delete()

    messages.success(request, "Order placed successfully!")
    return redirect('order_summary', order_id=order.id)
@login_required
def order_summary(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order)
    return render(request, 'base/order_summary.html', {
        'order': order,
        'order_items': order_items
    })
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user, is_paid=True).order_by('-created_at')
    for order in orders:
        for item in order.items.all():
            item.total_price = item.quantity * item.plant.price
    return render(request, 'base/my_orders.html', {'orders': orders})
