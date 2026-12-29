FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/walmfml88886666/go2-intelligent-inspection-lab"
LABEL org.opencontainers.image.description="Go2 offline inspection planner and route replay"
WORKDIR /app
COPY patrol/ patrol/
USER 65532:65532
ENTRYPOINT ["python", "-B", "-m", "patrol"]
CMD ["boxes"]
