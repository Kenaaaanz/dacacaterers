from django import forms

from .models import BookingRequest, Inquiry


DATE_WIDGET = forms.DateInput(
    format="%Y-%m-%d",
    attrs={
        "type": "text",
        "placeholder": "YYYY-MM-DD",
        "inputmode": "numeric",
        "pattern": r"\d{4}-\d{2}-\d{2}",
        "title": "Enter the date as YYYY-MM-DD.",
    },
)
DATE_HELP_TEXT = "Format: YYYY-MM-DD (for example, 2027-08-21)."

FIELD_PLACEHOLDERS = {
    "name": "Your first and last name",
    "email": "you@example.com",
    "phone": "+254 7XX XXX XXX",
    "event_type": "e.g. wedding, private dinner",
    "guest_count": "e.g. 120",
    "message": "Tell us a little about what you have in mind",
    "venue": "Venue or town, if known",
    "details": "Share any details that will help us plan",
}


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            placeholder = FIELD_PLACEHOLDERS.get(name)
            if placeholder:
                field.widget.attrs["placeholder"] = placeholder


class InquiryForm(StyledFormMixin, forms.ModelForm):
    event_date = forms.DateField(
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=DATE_WIDGET,
        help_text=DATE_HELP_TEXT,
    )

    class Meta:
        model = Inquiry
        fields = ["name", "email", "phone", "event_type", "event_date", "guest_count", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
        }


class BookingRequestForm(StyledFormMixin, forms.ModelForm):
    event_date = forms.DateField(
        input_formats=["%Y-%m-%d"],
        widget=DATE_WIDGET,
        help_text=DATE_HELP_TEXT,
    )

    class Meta:
        model = BookingRequest
        fields = [
            "name",
            "email",
            "phone",
            "event_type",
            "event_date",
            "guest_count",
            "venue",
            "details",
        ]
        widgets = {
            "details": forms.Textarea(attrs={"rows": 4}),
        }
