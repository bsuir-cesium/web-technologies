class FormBuilder:
    def __init__(self, method: str, action: str, submit_text: str) -> None:
        self.method = method
        self.action = action
        self.submit_text = submit_text
        self.fields: list[str] = []

    def add_text_field(self, name: str, default_value: str = "") -> FormBuilder:
        field_html = f'<input type="text" name="{name}" value="{default_value}" />'
        self.fields.append(field_html)
        return self

    def add_radio_group(self, name: str, options: list[str]) -> FormBuilder:
        radio_parts = []
        for option in options:
            radio_parts.append(f'<input type="radio" name="{name}" value="{option}" />')
        self.fields.append("\n  ".join(radio_parts))
        return self

    def get_form(self) -> str:
        fields_str = "\n  ".join(self.fields)
        html_form = (
            f'<form method="{self.method.lower()}" action="{self.action}">\n'
            f"  {fields_str}\n"
            f'  <input type="submit" value="{self.submit_text}" />\n'
            f"</form>"
        )
        return html_form


if __name__ == "__main__":
    form = FormBuilder("POST", "/destination", "Send!")
    form.add_text_field("someName", "Default value")
    form.add_radio_group("someRadioName", ["A", "B"])
    print(form.get_form())
