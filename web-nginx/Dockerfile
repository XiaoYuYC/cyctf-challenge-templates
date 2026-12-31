FROM nginxinc/nginx-unprivileged:stable-alpine@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03
WORKDIR /app
COPY --chmod=0555 entrypoint.sh /app/entrypoint.sh
COPY --chmod=0444 nginx.conf /app/nginx.conf
USER 65532:65532
EXPOSE 8080/tcp
ENTRYPOINT ["/app/entrypoint.sh"]
