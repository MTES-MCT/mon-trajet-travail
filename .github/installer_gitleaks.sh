#!/bin/sh
# Installe gitleaks sur la machine de GitHub, à version figée et empreinte vérifiée.
# L'action officielle de gitleaks demande une licence payante pour une organisation.
set -eu
version=8.30.1
empreinte=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
archive="$RUNNER_TEMP/gitleaks.tar.gz"

curl --fail --silent --show-error --location --retry 3 --output "$archive" \
  "https://github.com/gitleaks/gitleaks/releases/download/v$version/gitleaks_${version}_linux_x64.tar.gz"
echo "$empreinte  $archive" | sha256sum --check
sudo tar -xzf "$archive" -C /usr/local/bin gitleaks
gitleaks version
