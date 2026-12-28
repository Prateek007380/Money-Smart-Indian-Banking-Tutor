FROM python:3.12-slim
WORKDIR /app
COPY services/module4_offline/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared ./shared
COPY services/module4_offline ./services/module4_offline
WORKDIR /app/services/module4_offline
EXPOSE 8005
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8005"]
