FROM nginxinc/nginx-unprivileged:stable-alpine@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 nginx.conf /app/nginx.conf
USER 65532:65532
EXPOSE 8080/tcp
HEALTHCHECK --interval=2s --timeout=2s --start-period=3s \
    CMD unset CYCTF_FLAG; exec busybox nc -n -w 1 127.0.0.1 8080 </dev/null >/dev/null
ENTRYPOINT ["/app/entrypoint.sh"]
