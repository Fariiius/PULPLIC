FROM python:3.12-slim

RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

WORKDIR /app

COPY --chown=user backend/ backend/
COPY --chown=user frontend/ frontend/

RUN pip install --no-cache-dir -r backend/requirements.txt

EXPOSE 7860

CMD ["sh", "-c", "cd backend && uvicorn app:app --host 0.0.0.0 --port 7860"]