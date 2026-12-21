FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg poppler-utils fonts-dejavu-core nodejs && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 school && mkdir data && chown school data
COPY *.py *.LICENSE package.json ./
COPY static ./static
USER school
EXPOSE 8000
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8000","--no-access-log","--limit-concurrency","32"]
