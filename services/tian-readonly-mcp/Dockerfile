FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY services/tian-readonly-mcp/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY . /app
RUN useradd --create-home --uid 10001 eis && chown -R eis:eis /app
USER 10001:10001
EXPOSE 8000
CMD ["python", "services/tian-readonly-mcp/server.py", "--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8000"]
