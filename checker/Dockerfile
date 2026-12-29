FROM python:3.13-alpine
WORKDIR /app
COPY  requirements.txt  .
RUN pip install --no-cache-dir -r requirements.txt
RUN adduser -D dog
COPY checker.py .
USER dog
CMD ["python", "checker.py"]
