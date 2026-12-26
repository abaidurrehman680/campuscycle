FROM python:3.12-slim

WORKDIR /app

COPY requirements-prod.txt .
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY . .
RUN chmod +x render_start.sh

ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8000
ENV EMBEDDING_BACKEND=tfidf

EXPOSE 8000

CMD ["./render_start.sh"]
