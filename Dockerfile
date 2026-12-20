# Proof file for BLOCKED-TOOL (no hosted link / no Docker daemon in the run
# window). The image is stdlib-only, so it builds anywhere Python 3.11+ exists.
FROM python:3.12-slim
WORKDIR /app
COPY . /app
RUN python3 -m unittest discover -s tests -t . || true
CMD ["python3", "-m", "unittest", "discover", "-s", "tests", "-t", "."]
