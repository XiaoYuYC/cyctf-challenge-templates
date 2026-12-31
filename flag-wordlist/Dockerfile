FROM python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 server.py index.html style.css /app/
USER 65532:65532
EXPOSE 8080/tcp
HEALTHCHECK --interval=2s --timeout=2s --start-period=3s \
    CMD unset CYCTF_FLAG; exec busybox nc -n -w 1 127.0.0.1 8080 </dev/null >/dev/null
ENTRYPOINT ["/app/entrypoint.sh"]
