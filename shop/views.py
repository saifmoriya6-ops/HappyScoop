from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Category, Product, Order, OrderItem, Profile, Review

def home(request):
    featured = Product.objects.filter(is_active=True).order_by("-created_at")[:8]
    return render(request, "shop/home.html", {"featured": featured, "categories": Category.objects.all()})

def products(request):
    items = Product.objects.filter(is_active=True).select_related("category")
    category_id = request.GET.get("category")
    search = request.GET.get("q", "").strip()
    if category_id: items = items.filter(category_id=category_id)
    if search: items = items.filter(name__icontains=search) | items.filter(flavor__icontains=search)
    return render(request, "shop/products.html", {"products": items, "categories": Category.objects.all(), "selected": category_id, "q": search})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(request, "shop/product_detail.html", {"product": product})

def register(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        phone = request.POST.get("phone", "").strip()
        if not username or not password:
            messages.error(request, "Username and password are required.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "This username is already taken.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.profile.phone = phone
            user.profile.save()
            login(request, user)
            return redirect("home")
    return render(request, "shop/register.html")

def login_view(request):
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user:
            login(request, user)
            return redirect("home")
        messages.error(request, "Invalid username or password.")
    return render(request, "shop/login.html")

def logout_view(request):
    logout(request)
    return redirect("home")

def _cart_products(request):
    cart_data = request.session.get("cart", {})
    rows, total = [], Decimal("0.00")
    for product_id, quantity in cart_data.items():
        product = Product.objects.filter(pk=product_id, is_active=True).first()
        if product:
            qty = int(quantity)
            subtotal = product.price * qty
            rows.append({"product": product, "quantity": qty, "subtotal": subtotal})
            total += subtotal
    return rows, total

@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    cart_data = request.session.get("cart", {})
    key = str(product.pk)
    cart_data[key] = int(cart_data.get(key, 0)) + 1
    request.session["cart"] = cart_data
    messages.success(request, f"{product.name} added to your cart.")
    return redirect(request.META.get("HTTP_REFERER", "products"))

def cart(request):
    rows, total = _cart_products(request)
    return render(request, "shop/cart.html", {"rows": rows, "total": total})

@require_POST
def update_cart(request, pk):
    cart_data = request.session.get("cart", {})
    qty = int(request.POST.get("quantity", 1))
    if qty <= 0: cart_data.pop(str(pk), None)
    else: cart_data[str(pk)] = min(qty, 99)
    request.session["cart"] = cart_data
    return redirect("cart")

@require_POST
def remove_from_cart(request, pk):
    cart_data = request.session.get("cart", {})
    cart_data.pop(str(pk), None)
    request.session["cart"] = cart_data
    return redirect("cart")

@login_required
@transaction.atomic
def checkout(request):
    rows, total = _cart_products(request)
    if not rows:
        messages.info(request, "Your cart is empty.")
        return redirect("products")
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        payment = request.POST.get("payment_method", "cod")
        if not full_name or not phone or not address:
            messages.error(request, "Please fill all delivery details.")
        else:
            for row in rows:
                if row["quantity"] > row["product"].stock:
                    messages.error(request, f"Only {row['product'].stock} left for {row['product'].name}.")
                    return redirect("cart")
            order = Order.objects.create(customer=request.user, full_name=full_name, phone=phone,
                address=address, payment_method=payment, total=total)
            for row in rows:
                product = Product.objects.select_for_update().get(pk=row["product"].pk)
                product.stock -= row["quantity"]
                product.save()
                OrderItem.objects.create(order=order, product=product, quantity=row["quantity"], price=product.price)
            request.session["cart"] = {}
            messages.success(request, f"Order #{order.pk} placed successfully.")
            return redirect("my_orders")
    return render(request, "shop/checkout.html", {"rows": rows, "total": total})

@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).prefetch_related("items__product")
    return render(request, "shop/my_orders.html", {"orders": orders})

def is_staff_user(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_staff_user)
def admin_dashboard(request):
    orders = Order.objects.select_related("customer", "delivery_person").order_by("-created_at")
    delivery_people = User.objects.filter(profile__role="delivery")
    return render(request, "shop/admin_dashboard.html", {"orders": orders, "delivery_people": delivery_people})

@user_passes_test(is_staff_user)
@require_POST
def assign_delivery(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    person = get_object_or_404(User, pk=request.POST.get("delivery_person"), profile__role="delivery")
    order.delivery_person = person
    order.status = "confirmed"
    order.save()
    messages.success(request, f"Order #{order.pk} assigned to {person.username}.")
    return redirect("admin_dashboard")

@login_required
def delivery_dashboard(request):
    if not hasattr(request.user, "profile") or request.user.profile.role != "delivery":
        messages.error(request, "Delivery person access only.")
        return redirect("home")
    orders = Order.objects.filter(delivery_person=request.user).order_by("-created_at")
    return render(request, "shop/delivery_dashboard.html", {"orders": orders})

@login_required
@require_POST
def update_delivery_status(request, order_id):
    if not hasattr(request.user, "profile") or request.user.profile.role != "delivery":
        return redirect("home")
    order = get_object_or_404(Order, pk=order_id, delivery_person=request.user)
    new_status = request.POST.get("status")
    allowed = {"packed", "out", "delivered"}
    if new_status in allowed:
        order.status = new_status
        order.save()
        messages.success(request, f"Order #{order.pk} status updated.")
    return redirect("delivery_dashboard")

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == "POST":
        rating = int(request.POST.get("rating", 5))
        if 1 <= rating <= 5:
            Review.objects.update_or_create(customer=request.user, product=product,
                defaults={"rating": rating, "comment": request.POST.get("comment", "")})
            messages.success(request, "Thank you for your review.")
    return redirect("product_detail", pk=product.pk)
