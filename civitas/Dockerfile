FROM python:3.12-slim
WORKDIR /civitas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV CIVITAS_SECRET_KEY=change-moi CIVITAS_ADMIN_PASSWORD=civitas2026
EXPOSE 8000
CMD ["python", "run.py", "--host", "0.0.0.0", "--port", "8000"]
