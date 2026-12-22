#!/bin/bash
# Some Codespaces regions drop full-size packets to PyPI (TLS handshakes hang).
# Use a smaller MTU for the codespace and for Docker containers.
sudo ip link set eth0 mtu 1400 || true
if [ "$(cat /etc/docker/daemon.json 2>/dev/null)" != '{"mtu":1400}' ]; then
  echo '{"mtu":1400}' | sudo tee /etc/docker/daemon.json >/dev/null
  sudo pkill dockerd; sleep 2
  sudo setsid nohup /usr/local/share/docker-init.sh true >/tmp/docker-init.log 2>&1 < /dev/null &
  for i in $(seq 1 30); do docker info >/dev/null 2>&1 && break; sleep 1; done
fi
