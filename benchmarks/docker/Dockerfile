FROM node:24-bookworm
RUN apt-get update -qq && apt-get install -y -qq postgresql >/dev/null && rm -rf /var/lib/apt/lists/*
RUN npm install -g --no-audit --no-fund pnpm@10 @openai/codex@0.180.0 @anthropic-ai/claude-code@2.1.358 @fission-ai/openspec@2.4.2 playwright@1.57.0
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/browsers
RUN playwright install --with-deps chromium >/dev/null
COPY uv agy /usr/local/bin/
ENV UV_TOOL_DIR=/opt/uv UV_TOOL_BIN_DIR=/usr/local/bin UV_PYTHON_DOWNLOADS=never
RUN uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v1.5.1
# dependencies only: no application source and no correct version live in the image
COPY deps/dashboard /opt/deps/dashboard
RUN cd /opt/deps/dashboard && pnpm install --frozen-lockfile
COPY deps/shortener /opt/deps/shortener
RUN cd /opt/deps/shortener && npm install --no-audit --no-fund
ENV IS_SANDBOX=1 OPENSPEC_TELEMETRY=0 DO_NOT_TRACK=1 NEXT_TELEMETRY_DISABLED=1 AUTH_TRUST_HOST=true \
    AUTH_SECRET=benchmark-only-not-a-secret POSTGRES_URL=postgres://bench:bench@127.0.0.1:5432/bench NODE_PATH=/usr/local/lib/node_modules
RUN git config --system user.name bench && git config --system user.email bench@example.invalid && git config --system init.defaultBranch main
