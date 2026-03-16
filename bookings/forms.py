from django import forms


class BookingProposalForm(forms.Form):
    proposed_rate = forms.DecimalField(max_digits=8, decimal_places=2)
    hours = forms.IntegerField(min_value=1, max_value=200)
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["proposed_rate"].widget.attrs.update({"class": "form-control", "placeholder": "Rate per hour"})
        self.fields["hours"].widget.attrs.update({"class": "form-control", "placeholder": "Total hours"})
        self.fields["note"].widget.attrs.update({"class": "form-control", "placeholder": "Add negotiation note"})
