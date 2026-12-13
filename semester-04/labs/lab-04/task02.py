from task01 import FormBuilder


class SafeFormBuilder(FormBuilder):
    def __init__(
        self,
        method: str,
        action: str,
        submit_text: str,
        request_data: dict[str, str] | None = None,
    ) -> None:
        super().__init__(method, action, submit_text)
        self.request_data: dict[str, str] = request_data if request_data is not None else {}

    def add_text_field(self, name: str, default_value: str = "") -> SafeFormBuilder:
        actual_value = self.request_data.get(name, default_value)
        super().add_text_field(name, actual_value)
        return self

    def add_radio_group(self, name: str, options: list[str]) -> SafeFormBuilder:
        selected_value = self.request_data.get(name)
        radio_parts = []

        for option in options:
            checked_attr = ' checked="checked"' if option == selected_value else ""
            radio_parts.append(
                f'<input type="radio" name="{name}" value="{option}"{checked_attr} />'
            )

        self.fields.append("\n  ".join(radio_parts))
        return self


if __name__ == "__main__":
    get_request = {"someName": "ABC", "someRadioName": "B"}

    form = SafeFormBuilder("POST", "/destination", "Send!", get_request)
    form.add_text_field("someName", "Default value")
    form.add_radio_group("someRadioName", ["A", "B"])
    form.add_text_field("otherName", "Default value 2")

    print(form.get_form())
