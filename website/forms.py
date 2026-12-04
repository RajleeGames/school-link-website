import secrets

from django import forms
from .models import DemoEnquiry


class DemoEnquiryForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput, label="")

    class Meta:
        model = DemoEnquiry
        fields = ["full_name", "school_name", "email", "phone", "inquiry_type", "message"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name", "autocomplete": "name"}),
            "school_name": forms.TextInput(attrs={"placeholder": "School name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "+255 ...", "autocomplete": "tel"}),
            "message": forms.Textarea(attrs={"placeholder": "What would you like to improve at your school?", "rows": 4}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("This form could not be submitted.")
        return ""


class SchoolRegistrationForm(forms.Form):
    """Website-only input: no school account is created in the website DB."""

    SCHOOL_TYPES = [("primary", "Primary"), ("secondary", "Secondary"), ("both", "Primary & Secondary")]
    MODES = [("day", "Day"), ("boarding", "Boarding"), ("both", "Day & Boarding")]

    school_name = forms.CharField(max_length=200, label="Registered school name")
    short_name = forms.CharField(max_length=80, required=False, label="School abbreviation")
    registration_number = forms.CharField(max_length=100, required=False, label="Registration number")
    school_type = forms.ChoiceField(choices=SCHOOL_TYPES, label="School level")
    school_mode = forms.ChoiceField(choices=MODES, label="School arrangement")
    region = forms.CharField(max_length=100)
    district = forms.CharField(max_length=100)
    estimated_students = forms.IntegerField(min_value=1, max_value=100000, required=False)
    school_email = forms.EmailField(label="Official school email")
    preferred_plan = forms.ChoiceField(choices=[("", "Discuss later"), ("starter", "Starter"), ("professional", "Professional"), ("enterprise", "Enterprise"), ("custom", "Custom quotation")], required=False)
    contact_name = forms.CharField(max_length=160, label="Applicant full name")
    applicant_role = forms.CharField(max_length=80, label="Your role at the school")
    contact_email = forms.EmailField(label="Applicant email")
    contact_phone = forms.CharField(
        max_length=30,
        label="Administrator login mobile number",
        widget=forms.TextInput(attrs={
            "autocomplete": "tel", "inputmode": "tel", "placeholder": "0712 345 678",
        }),
    )
    consent = forms.BooleanField(label="I am authorised to submit this request on behalf of the school.")
    website = forms.CharField(required=False, widget=forms.HiddenInput, label="")

    def clean_website(self):
        if self.cleaned_data["website"].strip():
            raise forms.ValidationError("Invalid application.")
        return ""

    def clean_contact_phone(self):
        import re

        phone = self.cleaned_data["contact_phone"].strip().replace(" ", "").replace("-", "")
        if not re.fullmatch(r"(?:\+255|255|0)[67]\d{8}", phone):
            raise forms.ValidationError("Enter a valid Tanzania mobile number, such as 0712345678.")
        return phone

    def payload(self):
        """Keep the existing Academy intake contract without asking for a username.

        Academy still stores an internal Django username for compatibility.
        It must never be derived from or displayed as the applicant's phone.
        Phone verification and access decisions belong to Academy, not this
        public website application form.
        """
        application = {key: self.cleaned_data.get(key, "") for key in (
            "school_name", "short_name", "registration_number", "school_type", "school_mode",
            "region", "district", "estimated_students", "school_email", "preferred_plan",
            "contact_name", "applicant_role", "contact_email", "contact_phone",
        )}
        application["requested_username"] = "sl_" + secrets.token_hex(12)
        return application
