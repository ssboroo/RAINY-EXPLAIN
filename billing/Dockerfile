FROM python:3.12-slim
WORKDIR /app
COPY billing/requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 10500 -m rainy && mkdir /data && chown rainy /data
COPY commercial/serial6.py commercial/issuer6.py /app/commercial/
COPY billing/server.py billing/google_auth.py /app/billing/
USER rainy
VOLUME ["/data"]
EXPOSE 8080
CMD ["python","-m","uvicorn","billing.server:app","--host","0.0.0.0","--port","8080","--workers","1","--no-access-log"]
