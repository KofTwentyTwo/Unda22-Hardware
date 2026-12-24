FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS build
WORKDIR /project
COPY deploy/website/packages.py deploy/website/
COPY website/downloads/1.0.0/SHA256SUMS.txt website/downloads/1.0.0/
COPY website/downloads/1.0.2/SHA256SUMS.txt website/downloads/1.0.2/
COPY website/downloads/1.1.0/SHA256SUMS.txt website/downloads/1.1.0/
COPY website/downloads/1.1.1/SHA256SUMS.txt website/downloads/1.1.1/
COPY website/downloads/1.2.1/SHA256SUMS.txt website/downloads/1.2.1/
RUN python -B deploy/website/packages.py
COPY . .
RUN python -B tools/build_downloads.py && python -B deploy/website/check.py

FROM cgr.dev/chainguard/nginx@sha256:7ff998da7f7fefcffe972025e06e69d1e4f351f37f51a512d2a0c22baeb8605a
LABEL org.opencontainers.image.title="Unda22 website" \
      org.opencontainers.image.source="https://git.kof22.com/KofTwentyTwo/Unda22-Hardware"
COPY deploy/website/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /project/website/ /srv/site/
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/usr/sbin/nginx"]
CMD ["-c", "/etc/nginx/nginx.conf", "-e", "/dev/stderr", "-g", "daemon off;"]
