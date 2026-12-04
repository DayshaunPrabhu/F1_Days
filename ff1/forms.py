from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import KartingBooking, TShirtOrder, UserProfile


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label="Email address", max_length=254)
    first_name = forms.CharField(label="First name", max_length=150)
    last_name = forms.CharField(label="Last name", max_length=150)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["username"].help_text = "Use 150 characters or fewer. Letters, digits and @/./+/-/_ only."
        self.fields["password1"].help_text = "Use a strong password that is not common or based on your personal details."


class AccountDetailsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")
        widgets = {
            "username": forms.TextInput(attrs={"autocomplete": "username"}),
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email


class ProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("photo",)
        widgets = {"photo": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png"})}


class KartingBookingForm(forms.ModelForm):
    class Meta:
        model = KartingBooking
        fields = ["name", "email", "location", "booking_date", "booking_time", "participants", "duration_minutes", "notes"]
        widgets = {
            "booking_date": forms.DateInput(attrs={"type": "date"}),
            "booking_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional requests"}),
        }

    def clean_participants(self):
        count = self.cleaned_data["participants"]
        if count < 1 or count > 12:
            raise forms.ValidationError("Choose between 1 and 12 participants.")
        return count


class TShirtOrderForm(forms.ModelForm):
    class Meta:
        model = TShirtOrder
        fields = ["team", "size", "quantity", "delivery_address"]
        widgets = {"delivery_address": forms.Textarea(attrs={"rows": 3, "placeholder": "Full delivery address"})}

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 1 or quantity > 10:
            raise forms.ValidationError("Choose a quantity between 1 and 10.")
        return quantity
