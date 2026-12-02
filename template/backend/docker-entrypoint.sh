#!/bin/sh
set -e

# Applique les migrations avant de démarrer l'API.
alembic upgrade head

exec "$@"
