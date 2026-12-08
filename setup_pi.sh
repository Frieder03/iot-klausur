#!/usr/bin/env bash
# Install everything the exam programs need. Run once on the Pi:  bash setup_pi.sh
cd "$(dirname "$0")"

echo "== system packages (Sense HAT, mosquitto clients) =="
sudo apt-get install -y sense-hat mosquitto-clients python3-venv \
  || echo "apt failed (no internet or no sudo?) - continuing"

echo "== Python packages in .venv =="
# --system-site-packages: the venv still sees sense_hat and gpiozero from apt
python3 -m venv --system-site-packages .venv
.venv/bin/pip install --upgrade "paho-mqtt>=2" flask requests \
  || echo "pip failed - the apt versions are used (paho 1.x works too)"

echo
echo "Done. In every new terminal:  source .venv/bin/activate && cd code"
