# Stage 1: Get binaries from official images
FROM streetwriters/identity:latest AS identity
FROM streetwriters/notesnook-sync:latest AS sync
FROM streetwriters/sse:latest AS sse
FROM streetwriters/monograph:latest AS monograph
FROM minio/minio:RELEASE.2024-07-29T22-14-52Z AS minio
FROM minio/mc:RELEASE.2024-07-26T13-08-44Z AS mc

# Stage 2: Final Image
FROM mcr.microsoft.com/dotnet/aspnet:8.0-bookworm-slim

# Install dependencies
RUN apt-get update && apt-get install -y \
    nginx \
    supervisor \
    wget \
    ca-certificates \
    libssl-dev \
    curl \
    jq \
    unzip \
    gnupg \
    libcurl4 \
    && rm -rf /var/lib/apt/lists/*

# Install MongoDB 7.0
RUN curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | \
   gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg && \
   echo "deb [ signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] http://repo.mongodb.org/apt/debian bookworm/mongodb-org/7.0 main" | \
   tee /etc/apt/sources.list.d/mongodb-org-7.0.list && \
   apt-get update && apt-get install -y mongodb-org-server mongodb-mongosh && \
   rm -rf /var/lib/apt/lists/*

# Install Node.js 18
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs

# Install Deno
RUN curl -fsSL https://deno.land/x/install/install.sh | sh && \
    mv /root/.deno/bin/deno /usr/local/bin/deno

# Copy Minio
COPY --from=minio /usr/bin/minio /usr/bin/minio
COPY --from=mc /usr/bin/mc /usr/bin/mc

# Copy Notesnook services
COPY --from=identity /app /app/identity
COPY --from=sync /app /app/sync
COPY --from=sse /app /app/sse
COPY --from=monograph /app /app/monograph

# Download and extract Web Client
ARG NOTESNOOK_VERSION=3.3.8
RUN mkdir -p /var/www/notesnook && \
    curl -L https://github.com/streetwriters/notesnook/releases/download/v${NOTESNOOK_VERSION}/notesnook_build_v${NOTESNOOK_VERSION}.zip -o /tmp/web.zip && \
    unzip /tmp/web.zip -d /var/www/notesnook && \
    rm /tmp/web.zip

# Copy configurations and scripts
COPY docker_entrypoint.sh /usr/local/bin/docker_entrypoint.sh
RUN chmod +x /usr/local/bin/docker_entrypoint.sh

COPY config.ts /usr/local/bin/notesnook-config
RUN chmod +x /usr/local/bin/notesnook-config

COPY nginx.conf /etc/nginx/sites-available/default
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

WORKDIR /data

EXPOSE 80

ENTRYPOINT ["docker_entrypoint.sh"]
