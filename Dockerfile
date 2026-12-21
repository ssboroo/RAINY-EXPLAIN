FROM debian:bookworm-slim AS speech
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake git ca-certificates
RUN git init /src && cd /src && git fetch --depth=1 https://github.com/espeak-ng/espeak-ng.git fe4ad0aa63a91d1ba3b90bb634e6aead00cd8aba && git checkout FETCH_HEAD
WORKDIR /src
RUN cmake -S . -B build -DCMAKE_INSTALL_PREFIX=/opt/voice -DBUILD_SHARED_LIBS=OFF -DUSE_ASYNC=OFF -DUSE_LIBSONIC=OFF -DUSE_SPEECHPLAYER=OFF -DUSE_MBROLA=OFF -DUSE_LIBPCAUDIO=OFF && cmake --build build -j2 && cmake --install build && /opt/voice/bin/espeak-ng -v mn -w /tmp/check.wav "Монгол хэл" && cp COPYING /opt/voice/
FROM python:3.12-slim-bookworm
COPY --from=speech /opt/voice /opt/voice
ENV ESPEAK_BIN=/opt/voice/bin/espeak-ng
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg poppler-utils fonts-dejavu-core nodejs tesseract-ocr tesseract-ocr-mon tesseract-ocr-eng && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 school && mkdir data backups && chown school data backups
COPY *.py *.LICENSE package.json ./
COPY verify.sh game.test.mjs ./
COPY static ./static
USER school
EXPOSE 8000
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8000","--no-access-log","--limit-concurrency","32"]
