from django import forms

from .models import FreelancerProfile


class FreelancerProfileForm(forms.ModelForm):
    class Meta:
        model = FreelancerProfile
        fields = [
            "full_name",
            "headline",
            "bio",
            "location",
            "profile_image",
            "resume_pdf",
            "website_url",
            "github_url",
            "linkedin_url",
            "education",
            "experience",
            "certifications",
            "skills_summary",
            "hourly_rate",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = "form-control"
            if name in {"bio", "education", "experience", "certifications", "skills_summary"}:
                field.widget.attrs["rows"] = 4
            if field.widget.__class__.__name__ in {"ClearableFileInput", "FileInput"}:
                css = "form-control"
            field.widget.attrs["class"] = css
            field.widget.attrs.setdefault("placeholder", field.label)
