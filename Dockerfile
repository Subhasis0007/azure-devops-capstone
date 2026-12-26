# Multi-stage, non-root, slim runtime
FROM python:3.12-slim AS build
WORKDIR /build
COPY app/ ./app/
RUN python -m compileall -q app
FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PORT=8080 APP_VERSION=1.0.0
RUN groupadd -r app && useradd -r -g app app
WORKDIR /srv
COPY --from=build /build/app ./app
USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"
CMD ["python","app/main.py"]
