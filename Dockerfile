FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Install gunicorn for production
RUN pip install --no-cache-dir gunicorn

COPY . /app/

EXPOSE 8000

CMD ["gunicorn", "onlinestore.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
