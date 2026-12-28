#!/usr/bin/env bash
set -euo pipefail

# FFmpeg and Playwright only need Ubuntu packages. Ignore unrelated runner
# feeds for both direct apt-get calls and Playwright's own apt-get update.
sources=/etc/apt/sources.list.d/ubuntu.sources
if [[ ! -f "$sources" ]]; then
  sources=/etc/apt/sources.list  # Ubuntu 22.04
fi

# Use Ubuntu's HTTPS archive instead of cloud-provider mirrors.
sudo sed -i -E \
  -e 's|mirror\+file:/etc/apt/apt-mirrors.txt|https://archive.ubuntu.com/ubuntu/|g' \
  -e 's|https?://[^ /]*archive\.ubuntu\.com/ubuntu/?|https://archive.ubuntu.com/ubuntu/|g' \
  "$sources"

sudo tee /etc/apt/apt.conf.d/80webarena-ci-network > /dev/null <<APT
Dir::Etc::sourcelist "$sources";
Dir::Etc::sourceparts "/dev/null";
Acquire::Retries "2";
Acquire::http::Timeout "30";
Acquire::https::Timeout "30";
APT
