from django import forms

from .models import Gig


class GigForm(forms.ModelForm):
    class Meta:
        model = Gig
        fields = [
            "title",
            "description",
            "category",
            "skill_tags",
            "project_url",
            "external_image_url",
            "apk_url",
            "demo_url",
            "price_per_hour",
            "delivery_time_days",
            "image",
            "is_active",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == "is_active":
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"
                field.widget.attrs.setdefault("placeholder", field.label)
        self.fields["category"].widget.attrs["class"] = "form-select"


class ContactFreelancerForm(forms.Form):
    name = forms.CharField(max_length=120)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), max_length=3000)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].widget.attrs.update({"class": "form-control", "placeholder": "Your name"})
        self.fields["email"].widget.attrs.update({"class": "form-control", "placeholder": "your@email.com"})
        self.fields["message"].widget.attrs.update({"class": "form-control", "placeholder": "Write your inquiry"})
