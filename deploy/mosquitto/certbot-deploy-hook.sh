#!/bin/sh
# Copies the Let's Encrypt certificate to Mosquitto after every renewal.
# Copy to /etc/letsencrypt/renewal-hooks/deploy/mosquitto.sh and chmod 755.
# Replace YOUR_DOMAIN with the real domain.
DOMAIN=YOUR_DOMAIN
install -m 640 -o root -g mosquitto /etc/letsencrypt/live/$DOMAIN/fullchain.pem /etc/mosquitto/certs/fullchain.pem
install -m 640 -o root -g mosquitto /etc/letsencrypt/live/$DOMAIN/privkey.pem /etc/mosquitto/certs/privkey.pem
systemctl restart mosquitto
