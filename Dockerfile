FROM python:3.11-slim

# Отключаем буферизацию вывода Python, чтобы логи сразу попадали в docker logs
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Копируем список зависимостей и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все файлы проекта (включая config.py и main.py)
COPY . .

# Запускаем скрипт
CMD ["python", "main.py"]
