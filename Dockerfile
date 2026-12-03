FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m app && chown -R app /app
USER app
ENV VORTEXA_PUBLIC=1 VORTEXA_HOST=0.0.0.0 VORTEXA_ALLOW_LAN=1 PYTHONUNBUFFERED=1
CMD ["sh", "-c", "VORTEXA_PORT=${PORT:-8766} python server.py"]
