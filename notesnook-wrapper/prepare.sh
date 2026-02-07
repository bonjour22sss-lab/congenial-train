#!/bin/bash
set -e

# Setup build environment for Notesnook StartOS package
apt-get update
apt-get install -y build-essential curl jq docker-buildx
