FROM node:24-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 server.mjs /app/server.mjs
USER 65532:65532
EXPOSE 8080/tcp
ENTRYPOINT ["/app/entrypoint.sh"]
