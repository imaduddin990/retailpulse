FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir fastapi==0.115.12 uvicorn[standard]==0.34.2 sqlalchemy==2.0.40 psycopg2-binary==2.9.10
COPY sources/mock_api /app/sources/mock_api
CMD ["uvicorn", "sources.mock_api.app:app", "--host", "0.0.0.0", "--port", "8000"]
