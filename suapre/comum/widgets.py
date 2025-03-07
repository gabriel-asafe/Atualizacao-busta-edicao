from django import forms


class AutocompleteWidget(forms.TextInput):
    template_name = "widgets/autocomplete.html"

    def __init__(self, data_url, attrs=None):
        super().__init__(attrs)
        self.data_url = data_url

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"].update(
            {
                "data_url": self.data_url,
            },
        )
        return context
