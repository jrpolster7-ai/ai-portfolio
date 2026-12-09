from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Public contact form. Saves a ContactMessage for Joe to read in the staff inbox."""

    # Spam trap: hidden from people with CSS, but simple bots fill in every field.
    # If it has a value, the view quietly throws the message away.
    website = forms.CharField(required=False, label="Leave this field empty")

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "message": forms.Textarea(attrs={"rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["website"].widget.attrs.update({"tabindex": "-1", "autocomplete": "off"})

    def full_clean(self):
        """After validation, add Bootstrap's red-outline class to fields with errors."""
        super().full_clean()
        for name in self.errors:
            if name in self.fields:
                widget = self.fields[name].widget
                widget.attrs["class"] = widget.attrs.get("class", "") + " is-invalid"

    def is_spam(self):
        return bool(self.cleaned_data.get("website"))
