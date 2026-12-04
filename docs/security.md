# Security

The brief asks how six things are secured. Each section says what is done,
why, and where to find it. "Planned" means the setting is written in
[deploy/](../deploy/) or in this document but is not live yet.

## 1. The IoT device (Raspberry Pi 5)

| Measure | Why |
|---|---|
| SSH with a key only; password login turned off | Nobody can guess their way in |
| Default `pi` account not used; own user with a strong password | Default accounts are the first thing attackers try |
| `sudo apt update && sudo apt full-upgrade` before the demo | Known security holes are patched |
| MQTT username and password kept in `/home/<user>/smart-plant/.env`, permissions `600` | Only that user can read them, and they are never in Git |
| The Pi only makes **outgoing** connections (to the broker) | No ports need to be opened on the home router |
| Every GPIO is 3.3 V and nothing on the breadboard uses more | Protects the hardware from damage |

Known issue: the Pi's SD card is not encrypted, so someone who takes the
card could read the MQTT password. That password can only publish to one
topic, and it can be changed on the broker in a minute.

## 2. Access to the IoT device

- The Pi is on a private home network and is not reachable from the internet.
- SSH is only allowed with my key.
- The Pi does not listen for commands, so a stolen broker password still
  cannot control it.

## 3. The communication channel (MQTT)

| Measure | Where |
|---|---|
| Only port **8883** (MQTT over TLS) is open to the internet. Plain MQTT (1883) only listens on `127.0.0.1` for the app | [deploy/mosquitto/smart-plant.conf](../deploy/mosquitto/smart-plant.conf) |
| `allow_anonymous false`: every client needs a username and password | same file |
| Passwords stored hashed in Mosquitto's password file (`mosquitto_passwd`) | created on the server, never committed |
| Access-control list: the Pi may **only publish** to `plant/pi-01/readings`; the app may **only read** `plant/+/readings` | [deploy/mosquitto/acl](../deploy/mosquitto/acl) |
| The Pi checks the broker's Let's Encrypt certificate, so it cannot be tricked into sending readings to a fake server | `publisher.py` uses `tls_set()` with the system CA store |
| The app checks every message before saving it (topic, expected fields only, values in range, device matches the topic, size limit) | `app/services/mqtt_listener.py`; tests in `tests/test_mqtt.py` |

## 4. Access to the database

| Measure | Why |
|---|---|
| MySQL listens on `127.0.0.1` only; port 3306 is closed in the AWS security group | The database can't be reached from the internet |
| The app uses its own user, `plantapp`, with only `SELECT, INSERT, UPDATE, DELETE` on the `plantmonitor` database | If the app were attacked it couldn't drop tables or read other databases |
| The root account has a strong password and `mysql_secure_installation` removes the test database and anonymous users | Not using the default setup |
| Passwords stored as **Argon2** hashes (`pwdlib`) | A leaked database does not reveal passwords |
| The database lives on an **encrypted EBS volume** (AWS KMS) | Data at rest is encrypted |
| SQLAlchemy queries (no SQL strings built from user input) | Protects against SQL injection |

## 5. Access to the web server

| Measure | Where |
|---|---|
| Every page and every `/api` route needs a signed-in user (the zero-mark rule) | `require_user` / `current_user` in `app/services/auth.py`; tests in `tests/test_auth.py` |
| Session cookie is signed with `SECRET_KEY`, `HttpOnly`, `SameSite=Lax`, `Secure` in production, and expires after 8 hours | `app/main.py`, `SESSION_HTTPS_ONLY=true` on the server |
| Login is rate-limited by Nginx (5 attempts a minute per IP) | [deploy/nginx/smart-plant.conf](../deploy/nginx/smart-plant.conf) |
| Uvicorn only listens on `127.0.0.1:8000`; Nginx is the only public web program | [deploy/systemd/smart-plant.service](../deploy/systemd/smart-plant.service) |
| Nginx config is our own, not the default site: `server_tokens off`, security headers (HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy) | same Nginx file |
| The app runs as its own Linux user with no login shell, not as root | systemd service |
| AWS security group only allows 22 (my IP only), 80 (redirects to HTTPS), 443 and 8883 | [deployment.md](deployment.md) |
| SSH to EC2 with a key only; root login off | [deployment.md](deployment.md) |

## 6. Data moving between parts

| Link | Protection |
|---|---|
| Browser → Nginx | HTTPS (TLS 1.2 / 1.3) with Let's Encrypt; HTTP is redirected; HSTS tells browsers to always use HTTPS |
| Pi → Mosquitto | MQTT over TLS on 8883 + username and password |
| Mosquitto → FastAPI | Localhost only (never leaves the server) + username and password |
| Nginx → FastAPI | Localhost only |
| FastAPI → MySQL | Localhost only + limited database user |

## Secrets

- Every secret (`SECRET_KEY`, database password, MQTT passwords) is in a
  `.env` file with permissions `600`. `.env` is in `.gitignore`.
- `.env.example` shows the names only, never real values.
- `SECRET_KEY` is 48 random characters made with `secrets.token_urlsafe(48)`.
- `app/create_dev_user.py` asks for the password when it runs instead of
  keeping one in the code. An earlier version had a fixed development
  password; it was only ever used locally and is never used on the live
  server.

## Known issues

- SD card on the Pi is not encrypted (see section 1).
- No ADC, so soil and light are only two levels (Dry/Wet, Light/Dark).
- One device only; a second Pi would need its own MQTT user and ACL line.
