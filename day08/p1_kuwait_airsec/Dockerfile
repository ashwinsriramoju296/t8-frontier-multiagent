FROM python:3.12-slim
WORKDIR /app
LABEL org.opencontainers.image.title="t8-day08-p1-airguard-kw"
COPY day08/p1_kuwait_airsec/ /app/
COPY day08/agent_log_p1.json /app/agent_log_p1.json
CMD ["python3", "pipeline.py"]
