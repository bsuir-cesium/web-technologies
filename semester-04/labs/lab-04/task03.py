import datetime


class Logger:
    def __init__(self, output_mode: str = "screen", filename: str = "log.txt") -> None:
        self.output_mode = output_mode
        self.filename = filename

    def log(self, message: str) -> None:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        formatted_message = f"[{now}] {message}"

        if self.output_mode == "file":
            with open(self.filename, "a", encoding="utf-8") as f:
                f.write(formatted_message + "\n")
        else:
            print(formatted_message)


if __name__ == "__main__":
    console_logger = Logger(output_mode="screen")
    console_logger.log("Программа успешно запущена.")
    console_logger.log("Ожидание подключений...")

    file_logger = Logger(output_mode="file", filename="app.log")
    file_logger.log("Пользователь авторизован.")
    file_logger.log("Ошибка базы данных: тайм-аут.")
