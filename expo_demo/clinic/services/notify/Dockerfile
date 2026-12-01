FROM python:3.9-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends wkhtmltopdf fonts-noto-cjk \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PYTHONUNBUFFERED=1
EXPOSE 8090
CMD ["python", "-m", "notify.app"]
