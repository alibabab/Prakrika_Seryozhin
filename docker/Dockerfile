FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY data ./data

WORKDIR /app/src

# База знаний собирается на этапе сборки образа,
# поэтому после запуска контейнера агент сразу готов отвечать.
RUN python -c "from store import build; build()"

CMD ["python", "main.py"]
