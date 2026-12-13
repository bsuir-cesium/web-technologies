class TableBuilder:
    def __init__(self, **kwargs: str) -> None:
        self.attributes: dict[str, str] = kwargs
        self.headers = ""
        self.rows: list[str] = []

    def add_header(self, columns: list[str]) -> TableBuilder:
        ths = "".join(f"<th>{col}</th>" for col in columns)
        self.headers = f"<tr>{ths}</tr>"
        return self

    def add_row(self, row_data: list[str]) -> TableBuilder:
        tds = "".join(f"<td>{data}</td>" for data in row_data)
        self.rows.append(f"<tr>{tds}</tr>")
        return self

    def get_table(self) -> str:
        attr_str = ""
        for key, value in self.attributes.items():
            attr_name = "class" if key == "class_" else key
            attr_str += f' {attr_name}="{value}"'

        html_parts = [f"<table{attr_str}>"]

        if self.headers:
            html_parts.append(f"  {self.headers}")

        for row in self.rows:
            html_parts.append(f"  {row}")

        html_parts.append("</table>")
        return "\n".join(html_parts)


if __name__ == "__main__":
    table = TableBuilder(border="1", class_="data-table")
    (
        table.add_header(["Имя", "Возраст", "Город"])
        .add_row(["Иван", "25", "Москва"])
        .add_row(["Анна", "22", "Минск"])
        .add_row(["Петр", "30", "Гомель"])
    )
    print(table.get_table())
