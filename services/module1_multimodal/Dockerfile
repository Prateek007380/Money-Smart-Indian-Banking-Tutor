FROM python:3.12-slim
WORKDIR /app
COPY services/module1_multimodal/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared ./shared
COPY services/module1_multimodal ./services/module1_multimodal
WORKDIR /app/services/module1_multimodal
EXPOSE 8002
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
