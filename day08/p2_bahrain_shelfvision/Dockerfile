FROM python:3.12-slim
WORKDIR /app
LABEL org.opencontainers.image.title="t8-day08-p2-shelfvision-bh"
COPY day08/p2_bahrain_shelfvision/ /app/
COPY day08/agent_log_p2.json /app/agent_log_p2.json
CMD ["python3", "pipeline.py"]
