"""Demo forms for testing MVPFormView."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Column, Fieldset, Layout, Row
from django import forms
from mvp_forms.layout import Join

from .models import OrderLine, Product


class ProductForm(forms.ModelForm):
    """Simple product form for testing MVPFormMixin."""

    class Meta:
        model = Product
        fields = ["name", "description", "price"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class ContactForm(forms.Form):
    """Simple contact form for MVPFormView testing."""

    name = forms.CharField(
        max_length=100,
        help_text="Your full name",
        widget=forms.TextInput(attrs={"placeholder": "John Doe"}),
    )
    email = forms.EmailField(
        help_text="We'll never share your email",
        widget=forms.EmailInput(attrs={"placeholder": "john@example.com"}),
    )
    subject = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Optional subject line"}),
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5, "placeholder": "Your message..."}),
        help_text="Tell us what's on your mind",
    )
    subscribe = forms.BooleanField(
        required=False,
        label="Subscribe to newsletter",
        initial=False,
    )

    def clean_message(self):
        """Validate message is at least 10 characters."""
        message = self.cleaned_data.get("message", "")
        if len(message) < 10:
            raise forms.ValidationError("Message must be at least 10 characters long.")
        return message


class LayoutDemoForm(forms.Form):
    """Back the Complex Form demo page.

    Three Fieldsets — one of them laid out with a Row/Column pair — and an
    HTML block between the first two, exercising crispy_forms.layout beyond
    a single flat form (#311).
    """

    SHIPPING_METHOD_CHOICES = [
        ("standard", "Standard (3-5 days)"),
        ("express", "Express (1-2 days)"),
        ("overnight", "Overnight"),
    ]

    name = forms.CharField(max_length=100, help_text="Your full name")
    email = forms.EmailField(help_text="We'll never share your email")
    address = forms.CharField(max_length=200, label="Street address")
    city = forms.CharField(max_length=100)
    postal_code = forms.CharField(max_length=20, label="Postal code")
    shipping_method = forms.ChoiceField(
        choices=SHIPPING_METHOD_CHOICES, label="Shipping method"
    )
    newsletter = forms.BooleanField(required=False, label="Subscribe to our newsletter")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        # <c-mvp.form> (form_view.html) already renders the page's <form> tag;
        # form_tag=False stops crispy nesting a second one inside it — see
        # cotton/mvp/form/render.html's own comment, which requires this of every
        # helper regardless of caller.
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Fieldset("Contact details", "name", "email"),
            HTML(
                f'<p class="text-sm opacity-70">{"Where should we ship your order?"}</p>'
            ),
            Fieldset(
                "Shipping address",
                "address",
                Row(
                    Column("city", css_class="w-1/2"),
                    Column("postal_code", css_class="w-1/2"),
                    css_class="flex gap-4",
                ),
            ),
            Fieldset("Preferences", "shipping_method", "newsletter"),
        )


class LaidOutOrderLineForm(forms.ModelForm):
    """An order line whose helper puts a prefix before the quantity."""

    class Meta:
        model = OrderLine
        fields = ["quantity"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(Join(HTML("\N{MULTIPLICATION SIGN}"), "quantity"))
