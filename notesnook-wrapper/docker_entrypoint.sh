#!/bin/bash
set -e

# Data directories
mkdir -p /data/db /data/s3 /data/logs

# Load configuration from StartOS config script
if [ -f /data/config.json ]; then
    export INSTANCE_NAME=$(jq -r '."instance-name"' /data/config.json)
    export NOTESNOOK_API_SECRET=$(jq -r '."api-secret"' /data/config.json)
    export DISABLE_SIGNUPS=$(jq -r '."disable-signups"' /data/config.json)
    export SMTP_HOST=$(jq -r '.smtp.host // empty' /data/config.json)
    export SMTP_PORT=$(jq -r '.smtp.port // empty' /data/config.json)
    export SMTP_USERNAME=$(jq -r '.smtp.username // empty' /data/config.json)
    export SMTP_PASSWORD=$(jq -r '.smtp.password // empty' /data/config.json)
fi

# Initialize MongoDB Replica Set if not already done
if [ ! -f /data/db/.mongodb_initialized ]; then
    echo "Initializing MongoDB..."
    /usr/bin/mongod --bind_ip_all --replSet rs0 --dbpath /data/db --fork --logpath /data/logs/mongodb_init.log

    # Wait for MongoDB to start
    until mongosh --eval "db.runCommand('ping')" --quiet; do
        echo "Waiting for MongoDB..."
        sleep 2
    done

    # Initiate replica set
    mongosh --eval "rs.initiate()"
    echo "MongoDB initialized."

    # Kill the temporary mongod
    mongod --dbpath /data/db --shutdown
    touch /data/db/.mongodb_initialized
fi

# Internal credentials
if [ ! -f /data/.internal_creds ]; then
    MINIO_USER=$(cat /proc/sys/kernel/random/uuid | tr -d '-' | head -c 16)
    MINIO_PASS=$(cat /proc/sys/kernel/random/uuid | tr -d '-' | head -c 32)
    echo "MINIO_ROOT_USER=$MINIO_USER" > /data/.internal_creds
    echo "MINIO_ROOT_PASSWORD=$MINIO_PASS" >> /data/.internal_creds
fi
source /data/.internal_creds
export MINIO_ROOT_USER MINIO_ROOT_PASSWORD
export S3_ACCESS_KEY_ID=$MINIO_ROOT_USER
export S3_ACCESS_KEY=$MINIO_ROOT_PASSWORD

# Initialize Minio Bucket if not already done
if [ ! -f /data/s3/.minio_initialized ]; then
    echo "Initializing Minio..."
    /usr/bin/minio server /data/s3 --console-address :9090 &
    MINIO_PID=$!

    until curl -s http://127.0.0.1:9000/minio/health/live; do
        echo "Waiting for Minio..."
        sleep 2
    done

    mc alias set minio http://127.0.0.1:9000 $MINIO_ROOT_USER $MINIO_ROOT_PASSWORD
    mc mb minio/attachments

    kill $MINIO_PID
    touch /data/s3/.minio_initialized
    echo "Minio initialized."
fi

# Prepare environment variables for Notesnook
export INSTANCE_NAME="${INSTANCE_NAME:-My Notesnook}"
export NOTESNOOK_API_SECRET="${NOTESNOOK_API_SECRET:-$(cat /proc/sys/kernel/random/uuid)}"
export DISABLE_SIGNUPS="${DISABLE_SIGNUPS:-false}"

# Public URLs
export AUTH_SERVER_PUBLIC_URL="${AUTH_SERVER_PUBLIC_URL:-/auth}"
export NOTESNOOK_APP_PUBLIC_URL="${NOTESNOOK_APP_PUBLIC_URL:-/}"
export MONOGRAPH_PUBLIC_URL="${MONOGRAPH_PUBLIC_URL:-/monograph}"
export ATTACHMENTS_SERVER_PUBLIC_URL="${ATTACHMENTS_SERVER_PUBLIC_URL:-/api}"

# Internal Service Discovery
export NOTESNOOK_SERVER_PORT=5264
export NOTESNOOK_SERVER_HOST=127.0.0.1
export IDENTITY_SERVER_PORT=8264
export IDENTITY_SERVER_HOST=127.0.0.1
export SSE_SERVER_PORT=7264
export SSE_SERVER_HOST=127.0.0.1
export SELF_HOSTED=1

# Database and S3 connection strings
# Support both naming conventions
export MONGODB_CONNECTION_STRING="mongodb://127.0.0.1:27017/?replSet=rs0"
export MongoDB__ConnectionString=$MONGODB_CONNECTION_STRING
export MONGODB_DATABASE_NAME="notesnook"
export MongoDB__Database=$MONGODB_DATABASE_NAME
# Identity server specific
export IDENTITY_DATABASE_NAME="identity"

export S3_INTERNAL_SERVICE_URL="http://127.0.0.1:9000"
export FileStorage__S3__EndPoint=$S3_INTERNAL_SERVICE_URL
export S3_INTERNAL_BUCKET_NAME="attachments"
export FileStorage__S3__BucketName=$S3_INTERNAL_BUCKET_NAME
export FileStorage__S3__AccessKey=$S3_ACCESS_KEY_ID
export FileStorage__S3__SecretKey=$S3_ACCESS_KEY

# Start supervisord
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf
