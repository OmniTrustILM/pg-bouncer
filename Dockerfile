FROM edoburu/pgbouncer:v1.26.2-p0

LABEL org.opencontainers.image.authors="ILM <ilm@omnitrust.com>" \
      org.opencontainers.image.title="ILM PgBouncer" \
      org.opencontainers.image.description="PgBouncer image for ILM with current operating system packages" \
      org.opencontainers.image.source="https://github.com/OmniTrustILM/pg-bouncer"

# The workflows pass a new value in every run, so the upgrade below never comes from the build cache.
ARG PACKAGES_REFRESHED

USER root
RUN apk upgrade --no-cache
USER 70
