# Веб-технологии

## 4-й семестр · февраль — июнь 2026 года

| № | Работа на Python |
|---|---|
| 1 | [Информация об операционной системе через CGI](semester-04/labs/lab-01/) |
| 2 | [Типы данных, HTML-таблицы и параметры запроса](semester-04/labs/lab-02/) |
| 3 | [Обработка строк, файлов и данных форм](semester-04/labs/lab-03/) |
| 4 | [Классы для форм, журналов и работы с файлами](semester-04/labs/lab-04/) |
| 5 | [Поиск дубликатов, работа с каталогами и MySQL](semester-04/labs/lab-05/) |
| 6 | [Файловое хранилище на FastAPI и MySQL](semester-04/labs/lab-06/) |
| 7 | [Сбор изображений, данных о погоде и курсах валют](semester-04/labs/lab-07/) |
| 8 | [Рассылка, миниатюры, архивация, мониторинг и импорт CSV](semester-04/labs/lab-08/) |

Для ЛР1, 2, 5 и 7 используется общее окружение uv с Python 3.14. Тесты ЛР3 работают в том же окружении.

```sh
cd semester-04
uv sync --locked --all-packages
uv run --locked pytest -q labs/lab-01 labs/lab-02 labs/lab-03/tests.py
```

В [Makefile](semester-04/Makefile) цели `make lab1` и `make lab2` собирают и запускают CGI-приложения в Docker на порту 8080. Запускайте их по очереди. Цель `make typecheck` проверяет типы в этих двух работах. Скрипты ЛР5 для доступа к локальной MySQL читают `MYSQL_PASSWORD`.

ЛР6 использует отдельный [проект uv](semester-04/labs/lab-06/pyproject.toml). В каталоге работы скопируйте `.env.example` в `.env`, задайте пароли и случайное значение `JWT_SECRET`. Проверьте конфигурацию командой `docker compose -f docker-compose.yaml -f docker-compose.dev.yaml config --quiet`. Для запуска замените `config --quiet` на `up --build`. Веб-интерфейс доступен на порту 8000.

В ЛР8 зависимости перечислены в [requirements.txt](semester-04/labs/lab-08/requirements.txt). Запускайте скрипты из каталога работы. Для MySQL нужны переменные `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`. Для отправки писем дополнительно нужны `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` и `SMTP_FROM_EMAIL`.

## Лицензия

[WTFPL 2.0](LICENSE) распространяется только на собственные работы автора. Совместные работы и материалы других авторов в неё не входят.
