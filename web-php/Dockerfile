FROM php:8.4-cli-alpine@sha256:c9d55046ede7de592a7af08e95bad3d634c9872042ecc4dfc6c86309dc7a3f0e
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 router.php /app/router.php
USER 65532:65532
EXPOSE 8080/tcp
HEALTHCHECK --interval=2s --timeout=2s --start-period=3s \
    CMD unset CYCTF_FLAG; exec busybox nc -n -w 1 127.0.0.1 8080 </dev/null >/dev/null
ENTRYPOINT ["/app/entrypoint.sh"]
