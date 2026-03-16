from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import CustomUser


class RegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ("username", "email", "role", "phone_number", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["placeholder"] = f"Enter {field.label.lower()}"
        self.fields["role"].widget.attrs["class"] = "form-select"

    def clean_password1(self):
        password = self.cleaned_data.get("password1", "")
        if not any(char.isdigit() for char in password):
            raise forms.ValidationError("Password must contain at least one number.")
        if password.isalnum():
            raise forms.ValidationError("Password must contain at least one special character.")
        return password


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Username or Email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"class": "form-control", "placeholder": "Username or Email"})
        self.fields["password"].widget.attrs.update({"class": "form-control", "placeholder": "Password"})
