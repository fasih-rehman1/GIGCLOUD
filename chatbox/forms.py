from django import forms


class MessageForm(forms.Form):
    content = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), max_length=2000)
    offer_rate = forms.DecimalField(max_digits=8, decimal_places=2, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["content"].widget.attrs.update({"class": "form-control", "placeholder": "Write a message"})
        self.fields["offer_rate"].widget.attrs.update({"class": "form-control", "placeholder": "Optional counter-offer"})
