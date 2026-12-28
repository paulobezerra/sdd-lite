#!/bin/sh
# Starts a private PostgreSQL inside the container.
set -e
BIN=$(echo /usr/lib/postgresql/*/bin)
mkdir -p /tmp/pg && chown postgres /tmp/pg
su postgres -c "$BIN/initdb -D /tmp/pg/data -A trust >/dev/null && $BIN/pg_ctl -D /tmp/pg/data -l /tmp/pg/log -w -o '-k /tmp/pg -p 5432' start >/dev/null"
su postgres -c "psql -qh /tmp/pg -c \"CREATE ROLE bench LOGIN SUPERUSER PASSWORD 'bench'\" -c 'CREATE DATABASE bench OWNER bench'"
