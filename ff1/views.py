from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .forms import AccountDetailsForm, KartingBookingForm, ProfilePhotoForm, SignUpForm, TShirtOrderForm
from .models import KartingBooking, TShirtOrder, UserProfile


def home(request):
    return render(request, "ff1/home.html", {"show_login": request.GET.get("login") == "1"})


def register_user(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserProfile.objects.get_or_create(user=user)
        messages.success(request, "Your account is ready. Please log in to continue.")
        return redirect("login")
    if request.method == "POST":
        return render(request, "ff1/home.html", {"signup_form": form, "show_register": True})
    return render(request, "ff1/home.html", {"show_register": True})


def login_user(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username_or_email, password=password)
        if user is None and username_or_email:
            try:
                existing_user = User.objects.get(email__iexact=username_or_email)
                user = authenticate(request, username=existing_user.username, password=password)
            except User.DoesNotExist:
                user = None
        if user is not None and user.is_active:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.POST.get("next") or request.GET.get("next", "")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect("user_home")
        return render(request, "ff1/home.html", {
            "login_error": "Invalid username/email or password.",
            "login_identifier": username_or_email,
            "show_login": True,
        })
    return render(request, "ff1/home.html", {"show_login": True})


@login_required
def user_home(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, "user_home.html", {"profile": profile})


@login_required
def profile_page(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        account_form = AccountDetailsForm(request.POST, instance=request.user)
        photo_form = ProfilePhotoForm(request.POST, request.FILES, instance=profile)
        if account_form.is_valid() and photo_form.is_valid():
            account_form.save()
            photo_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("profile")
    else:
        account_form = AccountDetailsForm(instance=request.user)
        photo_form = ProfilePhotoForm(instance=profile)
    return render(request, "ff1/profile.html", {
        "account_form": account_form,
        "photo_form": photo_form,
        "profile": profile,
    })


@require_POST
def logout_user(request):
    logout(request)
    messages.success(request, "You have been logged out safely.")
    return redirect("home")


# ---------------- GO-KART BOOKINGS: Create, Read, Update, Delete ----------------
@login_required
def booking_list(request):
    booking_page = Paginator(KartingBooking.objects.filter(user=request.user), 8).get_page(request.GET.get("page"))
    return render(request, "ff1/booking_list.html", {"bookings": booking_page, "page_obj": booking_page})


@login_required
def booking_create(request):
    form = KartingBookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.user = request.user
        booking.save()
        messages.success(request, "Your go-kart booking has been saved.")
        return redirect("booking_list")
    return render(request, "ff1/booking_form.html", {"form": form, "page_title": "Book a Go-Kart Session", "button_text": "Create Booking"})


@login_required
def booking_update(request, pk):
    booking = get_object_or_404(KartingBooking, pk=pk, user=request.user)
    form = KartingBookingForm(request.POST or None, instance=booking)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your booking has been updated.")
        return redirect("booking_list")
    return render(request, "ff1/booking_form.html", {"form": form, "page_title": "Update Go-Kart Booking", "button_text": "Save Changes"})


@login_required
def booking_delete(request, pk):
    booking = get_object_or_404(KartingBooking, pk=pk, user=request.user)
    if request.method == "POST":
        booking.delete()
        messages.success(request, "Booking deleted.")
        return redirect("booking_list")
    return render(request, "ff1/booking_confirm_delete.html", {"item": booking, "cancel_url": "booking_list", "item_name": "this go-kart booking"})


# ---------------- F1 T-SHIRT ORDERS: Create, Read, Update, Delete ----------------
TEAM_PRICES = {
    "Ferrari": Decimal("45.00"),
    "McLaren": Decimal("42.00"),
    "Mercedes": Decimal("44.00"),
    "Red Bull Racing": Decimal("43.00"),
    "Aston Martin": Decimal("40.00"),
}


@login_required
def order_list(request):
    order_page = Paginator(TShirtOrder.objects.filter(user=request.user), 8).get_page(request.GET.get("page"))
    return render(request, "ff1/order_list.html", {"orders": order_page, "page_obj": order_page})


@login_required
def order_create(request):
    form = TShirtOrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.user = request.user
        order.unit_price = TEAM_PRICES.get(order.team, Decimal("35.00"))
        order.save()
        messages.success(request, "Your T-shirt order has been placed. Demo only: no payment was charged.")
        return redirect("order_list")
    return render(request, "ff1/order_form.html", {"form": form, "page_title": "Buy an F1 T-Shirt", "button_text": "Place Order"})


@login_required
def order_update(request, pk):
    order = get_object_or_404(TShirtOrder, pk=pk, user=request.user)
    form = TShirtOrderForm(request.POST or None, instance=order)
    if request.method == "POST" and form.is_valid():
        updated_order = form.save(commit=False)
        updated_order.unit_price = TEAM_PRICES.get(updated_order.team, Decimal("35.00"))
        updated_order.save()
        messages.success(request, "Your T-shirt order has been updated.")
        return redirect("order_list")
    return render(request, "ff1/order_form.html", {"form": form, "page_title": "Update T-Shirt Order", "button_text": "Save Changes"})


@login_required
def order_delete(request, pk):
    order = get_object_or_404(TShirtOrder, pk=pk, user=request.user)
    if request.method == "POST":
        order.delete()
        messages.success(request, "T-shirt order deleted.")
        return redirect("order_list")
    return render(request, "ff1/booking_confirm_delete.html", {"item": order, "cancel_url": "order_list", "item_name": "this T-shirt order"})
