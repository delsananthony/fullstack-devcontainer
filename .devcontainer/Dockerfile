# .devcontainer/Dockerfile
# syntax=docker/dockerfile:1
FROM node:24-bookworm-slim AS base

ENV DEBIAN_FRONTEND=noninteractive

# 1. Sudo for the base image's `node` user + minimal Python runtime (drop python3-dev if not compiling C extensions)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      git \
      python3 \
      python3-venv \
      python3-dev \
      sudo \
    && echo "node ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/node \
    && rm -rf /var/lib/apt/lists/*

# 2. Grab only the uv and bun binaries from their official images
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
COPY --from=oven/bun:1-slim /usr/local/bin/bun /usr/local/bin/bun
RUN ln -s bun /usr/local/bin/bunx

# 3. Claude Code (Node.js and npm come from the base image)
RUN npm install -g --no-audit --no-fund @anthropic-ai/claude-code \
    && npm cache clean --force

USER node
WORKDIR /workspace
