#!/bin/sh
# Construit le site et le met en ligne sur Cloudflare (compte Spokedia).
# Refuse de publier des modifications non commitées : ce qui est en ligne = ce qui est dans git.
set -e
cd "$(dirname "$0")"
if ! git diff --quiet HEAD; then
  echo "Des modifications ne sont pas commitées : commite-les avant de publier." >&2
  exit 1
fi
rm -rf out
npm run build
find out -name .DS_Store -delete
wrangler deploy "$@"
