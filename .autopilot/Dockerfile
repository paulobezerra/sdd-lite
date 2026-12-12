FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl git jq python3 ripgrep \
 && rm -rf /var/lib/apt/lists/*

# CLIs live outside the home directory, which is a volume that keeps the logins.
RUN npm install -g @anthropic-ai/claude-code @openai/codex \
 && curl -fsSL https://antigravity.google/cli/install.sh -o /tmp/agy.sh \
 && HOME=/tmp/agy bash /tmp/agy.sh \
 && install -m 755 "$(readlink -f /tmp/agy/.local/bin/agy)" /usr/local/bin/agy \
 && rm -rf /tmp/agy /tmp/agy.sh

# The "node" user has UID 1000.
RUN mkdir -p /workspace && chown node:node /workspace
USER node
WORKDIR /workspace
CMD ["sleep", "infinity"]
