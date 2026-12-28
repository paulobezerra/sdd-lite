#!/bin/sh
# Builds the benchmark image from the manifests, without any application source.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cache="$HOME/.cache/sdd-lite-bench"
ctx="$cache/build"
rm -rf "$ctx" && mkdir -p "$ctx/deps/dashboard" "$ctx/deps/shortener"
python3 -I "$here/dashboard/prepare.py" "$cache/apps/manifests" "$cache/apps"
cp "$cache/apps/manifests/package.json" "$cache/apps/manifests/pnpm-lock.yaml" "$cache/apps/manifests/pnpm-workspace.yaml" "$ctx/deps/dashboard/"
cp "$here/scenarios/new-application/skeleton/package.json" "$ctx/deps/shortener/"
cp -L "$(command -v uv)" "$(command -v agy)" "$ctx/"
cp "$here/docker/Dockerfile" "$ctx/"
docker build -t sdd-bench:014 "$ctx"
