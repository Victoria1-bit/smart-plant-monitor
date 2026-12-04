# Deploying to AWS

One EC2 server runs everything: Nginx (HTTPS), the FastAPI app, Mosquitto
(MQTT) and MySQL. The config files are in [deploy/](../deploy/).
Replace `YOUR_DOMAIN` everywhere with the real domain, e.g. `plant.example.com`.

## 0. Before you start

1. **AWS account.** Sign up at <https://aws.amazon.com>. You need a card and
   a phone for verification. Choose the free plan if offered.
2. **Budget alert.** In the AWS console search for *Budgets* → *Create budget*
   → *Zero spend budget* (or a €5 monthly budget) → your email. You get an
   email before anything costs money.
3. **Region.** Top right of the console, pick **Europe (Ireland) eu-west-1**.
4. **Domain.** You need a domain you control. Options:
   - Free for a year with the GitHub Student Developer Pack
     (<https://education.github.com/pack>), e.g. Namecheap or Name.com offers.
   - Or buy a cheap one (often €1–3 for the first year for `.xyz`, `.site`, …).

## 1. Launch the server (EC2)

EC2 → *Launch instance*:

| Setting | Value |
|---|---|
| Name | `smart-plant` |
| Image | **Ubuntu Server 24.04 LTS** |
| Instance type | one marked **Free tier eligible** (e.g. `t3.micro`) |
| Key pair | *Create new key pair* → `smart-plant-key`, type ED25519, `.pem`. Save it; you can't download it again |
| Network → security group | Create one called `smart-plant-sg` with the rules below |
| Storage | 16 GB gp3, and under *Advanced* set **Encrypted: Yes** (default KMS key). This is the "data at rest" encryption |

Security group inbound rules (nothing else):

| Type | Port | Source | Why |
|---|---|---|---|
| SSH | 22 | **My IP** | Only you can log in |
| HTTP | 80 | Anywhere | Redirects to HTTPS; needed by Let's Encrypt |
| HTTPS | 443 | Anywhere | The website |
| Custom TCP | 8883 | Anywhere | MQTT over TLS for the Pi |

Then: EC2 → *Elastic IPs* → *Allocate* → *Associate* it with the instance,
so the address never changes.

## 2. Point the domain at the server

At your domain provider, add an **A record**: host `@` (or a subdomain such as
`plant`) → the Elastic IP. Check it after a few minutes with
`nslookup YOUR_DOMAIN`.

## 3. Log in and update

```bash
chmod 400 ~/Downloads/smart-plant-key.pem
ssh -i ~/Downloads/smart-plant-key.pem ubuntu@YOUR_DOMAIN

sudo apt update && sudo apt full-upgrade -y
sudo apt install -y nginx mosquitto mosquitto-clients mysql-server \
    python3-venv git certbot python3-certbot-nginx ufw
```

Turn off SSH passwords and root login:

```bash
printf 'PasswordAuthentication no\nPermitRootLogin no\n' | sudo tee /etc/ssh/sshd_config.d/90-hardening.conf
sudo systemctl restart ssh
```

Firewall on the server too (as well as the security group):

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw allow 8883/tcp
sudo ufw enable
```

## 4. MySQL

```bash
sudo mysql_secure_installation        # remove anonymous users and the test DB
```

Edit `deploy/mysql/create_app_user.sql`, replace `CHANGE_ME` with a long
random password (`python3 -c "import secrets; print(secrets.token_urlsafe(32))"`),
then run it: `sudo mysql < create_app_user.sql`.
MySQL on Ubuntu only listens on 127.0.0.1 by default; check with
`sudo ss -tlnp | grep 3306`.

## 5. The app

```bash
sudo adduser --system --group --home /opt/smart-plant-monitor plantapp
sudo git clone https://github.com/Victoria1-bit/smart-plant-monitor.git /opt/smart-plant-monitor
cd /opt/smart-plant-monitor
sudo python3 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt -c constraints.txt
sudo cp .env.example .env
sudo nano .env
```

In `.env` set:

```
ENVIRONMENT=production
DATABASE_URL=mysql+pymysql://plantapp:THE_DB_PASSWORD@127.0.0.1:3306/plantmonitor
SECRET_KEY=<python3 -c "import secrets; print(secrets.token_urlsafe(48))">
SESSION_HTTPS_ONLY=true
SIMULATE_READINGS=false
MQTT_ENABLED=true
MQTT_BROKER=127.0.0.1
MQTT_PORT=1883
MQTT_USERNAME=plant-server
MQTT_PASSWORD=<the plant-server password from step 8>
```

Lock it down and start the service:

```bash
sudo chown -R plantapp:plantapp /opt/smart-plant-monitor
sudo chmod 600 /opt/smart-plant-monitor/.env
sudo cp deploy/systemd/smart-plant.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now smart-plant
curl -I http://127.0.0.1:8000/login   # should answer 200
```

After the first start has made the tables, take away the CREATE right:

```bash
sudo mysql -e "REVOKE CREATE, INDEX ON plantmonitor.* FROM 'plantapp'@'localhost';"
```

## 6. Nginx (not the default site)

```bash
sudo cp deploy/nginx/smart-plant.conf /etc/nginx/sites-available/smart-plant
sudo sed -i 's/YOUR_DOMAIN/your.real.domain/g' /etc/nginx/sites-available/smart-plant
sudo ln -s /etc/nginx/sites-available/smart-plant /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

## 7. HTTPS certificate

```bash
sudo certbot --nginx -d YOUR_DOMAIN --redirect -m you@example.com --agree-tos
sudo certbot renew --dry-run          # checks automatic renewal works
```

Open `https://YOUR_DOMAIN`: you should get the login page with a padlock.

## 8. Mosquitto (MQTT with TLS, passwords and ACL)

```bash
# certificate for Mosquitto, copied again after every renewal
sudo mkdir -p /etc/mosquitto/certs
sudo cp deploy/mosquitto/certbot-deploy-hook.sh /etc/letsencrypt/renewal-hooks/deploy/mosquitto.sh
sudo sed -i 's/YOUR_DOMAIN/your.real.domain/' /etc/letsencrypt/renewal-hooks/deploy/mosquitto.sh
sudo chmod 755 /etc/letsencrypt/renewal-hooks/deploy/mosquitto.sh
sudo /etc/letsencrypt/renewal-hooks/deploy/mosquitto.sh

# users (each asks for a password)
sudo mosquitto_passwd -c /etc/mosquitto/passwd pi-01
sudo mosquitto_passwd /etc/mosquitto/passwd plant-server

# settings + access-control list
sudo cp deploy/mosquitto/smart-plant.conf /etc/mosquitto/conf.d/
sudo cp deploy/mosquitto/acl /etc/mosquitto/acl
sudo chown root:mosquitto /etc/mosquitto/passwd /etc/mosquitto/acl
sudo chmod 640 /etc/mosquitto/passwd /etc/mosquitto/acl
sudo systemctl restart mosquitto
```

Test from your laptop (needs `mosquitto-clients`):

```bash
# should work: the Pi user publishing to its own topic over TLS
mosquitto_pub -h YOUR_DOMAIN -p 8883 --capath /etc/ssl/certs \
  -u pi-01 -P 'THE_PI_PASSWORD' -t plant/pi-01/readings -m '{"test":1}'

# should be refused: no password
mosquitto_pub -h YOUR_DOMAIN -p 8883 --capath /etc/ssl/certs -t plant/pi-01/readings -m hi

# should be refused: plain MQTT from outside
mosquitto_pub -h YOUR_DOMAIN -p 1883 -t test -m hi
```

## 9. Checks before the demo

- [ ] `https://YOUR_DOMAIN` shows the login page with a padlock; `http://` redirects
- [ ] `/`, `/history`, `/settings` and every `/api/...` need a login
- [ ] `sudo ss -tlnp` shows 8000, 1883 and 3306 on 127.0.0.1 only
- [ ] MQTT without a password is refused
- [ ] `.env` is `-rw-------` and owned by `plantapp`
- [ ] Storage volume shows **Encrypted: Yes** in EC2 → Volumes
- [ ] The repo has no real passwords or keys (`git log -p | grep -i password`)
