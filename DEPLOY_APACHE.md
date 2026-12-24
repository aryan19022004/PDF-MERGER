# Deployment Guide (EC2 + Apache + Gunicorn, No Docker)

This guide covers deploying **DocBind** directly on Ubuntu EC2 with **Apache** as reverse proxy and **Gunicorn** managed by **systemd**. No MongoDB, Cloudinary, or Docker needed.

> **RAM Recommendation:** Use at least **t3.small (2 GB RAM)** or **t3.medium (4 GB RAM)**. LibreOffice + PyMuPDF + pandas can OOM on 1 GB instances (`t2.micro` / `t3.micro`).

---

## 1. Server Packages (Ubuntu)

```bash
sudo apt update && sudo apt install -y \
    python3 python3-venv python3-pip \
    libreoffice fonts-liberation \
    apache2
```

Enable Apache reverse proxy modules:

```bash
sudo a2enmod proxy proxy_http headers rewrite
sudo systemctl reload apache2
```

---

## 2. Project Setup & Python Environment

```bash
cd /var/www/pdf-merger   # or your project path
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Create your environment file (keep permissions restricted):

```bash
cp .env.example /etc/pdf-merger.env
sudo chmod 600 /etc/pdf-merger.env
sudo nano /etc/pdf-merger.env
```

Generate a strong `FLASK_SECRET_KEY`:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

- **Dev server (HTTP, no SSL):** keep `SESSION_COOKIE_SECURE=false` and leave `ADSENSE_*` blank.
- **Production server (HTTPS + domain):** set `SESSION_COOKIE_SECURE=true`, `SITE_URL=https://yourdomain.com`, and `CONTACT_EMAIL=you@yourdomain.com`.

---

## 3. Systemd Service for Gunicorn

Create `/etc/systemd/system/pdf-merger.service`:

```ini
[Unit]
Description=DocBind Flask App (Gunicorn)
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/pdf-merger
EnvironmentFile=/etc/pdf-merger.env
ExecStart=/var/www/pdf-merger/venv/bin/gunicorn \
    --bind 127.0.0.1:8000 \
    --workers 2 \
    --threads 2 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable & start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now pdf-merger
sudo systemctl status pdf-merger
curl http://127.0.0.1:8000/health
```

Check logs anytime:

```bash
sudo journalctl -u pdf-merger -f
```

---

## 4. Apache VirtualHost (Dev Server — HTTP, No SSL)

Create `/etc/apache2/sites-available/pdf-merger.conf`:

```apache
<VirtualHost *:80>
    ServerName YOUR_DEV_IP_OR_DOMAIN

    # Allow 16 MB uploads (slightly above Flask limit)
    LimitRequestBody 20971520

    ProxyPreserveHost On
    ProxyTimeout 150

    RequestHeader set X-Forwarded-Proto "http"
    RequestHeader set X-Forwarded-Port "80"

    Alias /static /var/www/pdf-merger/static
    <Directory /var/www/pdf-merger/static>
        Require all granted
    </Directory>
    ProxyPass /static !

    ProxyPass / http://127.0.0.1:8000/
    ProxyPassReverse / http://127.0.0.1:8000/

    ErrorLog ${APACHE_LOG_DIR}/pdf-merger-error.log
    CustomLog ${APACHE_LOG_DIR}/pdf-merger-access.log combined
</VirtualHost>
```

Enable the site and test:

```bash
sudo a2ensite pdf-merger.conf
# Optional: disable default site if using this as main site on port 80
# sudo a2dissite 000-default.conf
sudo apache2ctl configtest
sudo systemctl reload apache2
```

Ensure EC2 Security Group allows **Inbound TCP 80** (and **443** on production).

---

## 5. Production Server (Domain + SSL + Google AdSense)

Once your domain's DNS A-record points to the new production EC2 IP:

1. Update `ServerName yourdomain.com` and `ServerAlias www.yourdomain.com` in Apache config.
2. Install Certbot for Apache:
   ```bash
   sudo apt install -y certbot python3-certbot-apache
   sudo certbot --apache -d yourdomain.com -d www.yourdomain.com
   ```
3. In the HTTPS VirtualHost created by Certbot, verify:
   ```apache
   RequestHeader set X-Forwarded-Proto "https"
   RequestHeader set X-Forwarded-Port "443"
   ```
4. Update `/etc/pdf-merger.env`:
   ```env
   SESSION_COOKIE_SECURE=true
   SITE_URL=https://yourdomain.com
   CONTACT_EMAIL=support@yourdomain.com
   ```
5. After applying and getting approved on **Google AdSense**, add:
   ```env
   ADSENSE_CLIENT_ID=ca-pub-XXXXXXXXXXXXXXXX
   ADSENSE_PUBLISHER_ID=pub-XXXXXXXXXXXXXXXX
   ```
   (This automatically injects the AdSense script in `<head>` and populates `/ads.txt`.)
6. Restart services:
   ```bash
   sudo systemctl restart pdf-merger
   sudo systemctl reload apache2
   ```

---

## 6. Verification Checklist

- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] `/about`, `/contact`, `/privacy-policy`, `/terms`, `/disclaimer` load properly
- [ ] `/robots.txt`, `/sitemap.xml`, `/ads.txt` load properly
- [ ] Merge, Split, Protect, Unprotect, Watermark, Page Numbers work
- [ ] Word→PDF & PPT→PDF work (verifies LibreOffice installed)
- [ ] Uploading a file > 16 MB returns a clean error toast
