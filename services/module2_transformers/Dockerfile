FROM python:3.12-slim
WORKDIR /app
COPY services/module2_transformers/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared ./shared
COPY services/module2_transformers ./services/module2_transformers
WORKDIR /app/services/module2_transformers
EXPOSE 8003
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]
