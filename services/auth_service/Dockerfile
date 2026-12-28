FROM python:3.12-slim
WORKDIR /app
COPY services/auth_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared ./shared
COPY services/auth_service ./services/auth_service
WORKDIR /app/services/auth_service
EXPOSE 8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
