FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

COPY sandbox/worker.py /opt/preimagebench/worker.py
WORKDIR /work
ENTRYPOINT ["python", "-I", "-u", "/opt/preimagebench/worker.py"]
