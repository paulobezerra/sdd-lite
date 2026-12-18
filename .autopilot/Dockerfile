FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl git jq procps python3 ripgrep socat tini \
 && rm -rf /var/lib/apt/lists/*

# CLIs live outside the home directory, which is a volume that keeps the logins.
# They are pinned and owned by root, so they cannot update themselves.
RUN npm install -g @anthropic-ai/claude-code@2.1.346 @openai/codex@0.177.3 opencode-ai@1.19.6

# Antigravity's installer only offers the latest version, so fetch the pinned package it would use.
ARG AGY_URL=https://storage.googleapis.com/antigravity-public/antigravity-cli/1.5.30-6546581994995712/linux-x64/cli_linux_x64.tar.gz
ARG AGY_SHA512=de52a594377781005cf96e28736e15f9e198abec6c473a366ada3c96072798d37a6327c8af4e6297e9bada5f3a1419c686588d85d09ac59a38335525d99dc868
RUN curl -fsSL "$AGY_URL" -o /tmp/agy.tar.gz \
 && echo "$AGY_SHA512  /tmp/agy.tar.gz" | sha512sum -c - \
 && mkdir /tmp/agy && tar -xzf /tmp/agy.tar.gz -C /tmp/agy antigravity \
 && install -m 755 /tmp/agy/antigravity /usr/local/bin/agy \
 && rm -r /tmp/agy /tmp/agy.tar.gz

ARG HOST_UID
RUN userdel -r node \
 && useradd -m -u "$HOST_UID" -s /bin/bash agent \
 && mkdir -p /workspace/project /workspace/run \
 && chown -R agent:agent /workspace

COPY --chmod=0755 entrypoint.sh /usr/local/bin/agent-entrypoint
USER agent
WORKDIR /workspace/project
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/agent-entrypoint"]
CMD ["sleep", "infinity"]
