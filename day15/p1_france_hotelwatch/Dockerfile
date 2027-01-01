FROM python:3.12-slim
WORKDIR /app
COPY pipeline.py runner.py agent_log_p1.json README.md ./
RUN python3 runner.py || true
CMD ["python3", "runner.py"]
