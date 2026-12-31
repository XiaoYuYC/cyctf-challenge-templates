FROM node:24-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 server.mjs /app/server.mjs
USER 65532:65532
EXPOSE 8080/tcp
HEALTHCHECK --interval=2s --timeout=2s --start-period=3s \
    CMD unset CYCTF_FLAG; exec busybox nc -n -w 1 127.0.0.1 8080 </dev/null >/dev/null
ENTRYPOINT ["/app/entrypoint.sh"]
