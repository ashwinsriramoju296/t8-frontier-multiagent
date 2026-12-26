FROM python:3.12-slim
WORKDIR /app
LABEL org.opencontainers.image.title="t8-day08-p3-fxsentry-mc"
COPY day08/p3_monaco_fxsentry/ /app/
COPY day08/agent_log_p3.json /app/agent_log_p3.json
CMD ["python3", "pipeline.py"]
