# ArcGIS AllSource Architecture & Deployment

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────┐
│           Frontend Layer (Web/Mobile)                │
│  - Dashboard UI                                       │
│  - Map Visualizations                                │
│  - Report Generation                                 │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
┌──────────────────┐    ┌──────────────────┐
│  REST API Layer  │    │  WebSocket Layer │
│  (/api/...)      │    │  (Real-time)     │
└──────────┬───────┘    └────────┬─────────┘
           │                      │
           └──────────┬───────────┘
                      ▼
        ┌─────────────────────────────┐
        │   Application Logic Layer   │
        │  - Intelligence Engine      │
        │  - Data Fusion Engine       │
        │  - Threat Analysis Engine   │
        │  - Monitoring Engine        │
        └─────────────┬───────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
        ▼                           ▼
    ┌─────────────┐        ┌─────────────┐
    │  Database   │        │   Cache     │
    │  PostgreSQL │        │    Redis    │
    │  + PostGIS  │        │  Celery     │
    └─────────────┘        └─────────────┘
```

### Multi-Tier Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    PRESENTATION TIER                         │
│  Browser UI | Mobile App | External APIs | Dashboards       │
└──────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                    APPLICATION TIER                          │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Django Web Framework (REST + Channels)             │    │
│  │  ├─ REST API (DRF + drf-spectacular)               │    │
│  │  ├─ WebSocket Server (Channels)                    │    │
│  │  └─ Admin Interface                                │    │
│  └─────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Async Task Queue (Celery)                         │    │
│  │  ├─ Background Jobs                                │    │
│  │  ├─ Scheduled Tasks (Beat)                         │    │
│  │  └─ Data Fusion Pipeline                           │    │
│  └─────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
                         │
              ┌──────────┴──────────┐
              │                     │
              ▼                     ▼
┌──────────────────────┐   ┌──────────────────────┐
│  BUSINESS LOGIC TIER │   │  INTEGRATION TIER    │
│  ┌────────────────┐  │   │  ┌────────────────┐  │
│  │Intelligence    │  │   │  │External APIs   │  │
│  │Entity Mgmt     │  │   │  │├─ Twitter      │  │
│  ├────────────────┤  │   │  │├─ Google       │  │
│  │Data Fusion     │  │   │  │├─ Shodan       │  │
│  │├─ OSINT        │  │   │  │└─ Custom       │  │
│  │├─ SIGINT       │  │   │  └────────────────┘  │
│  │├─ IMINT        │  │   │                      │
│  │└─ Correlation  │  │   │  ┌────────────────┐  │
│  ├────────────────┤  │   │  │File I/O        │  │
│  │Threat Analysis │  │   │  │├─ GeoJSON      │  │
│  │├─ Scoring      │  │   │  │├─ Shapefiles   │  │
│  │├─ Anomalies    │  │   │  │└─ Rasters      │  │
│  │└─ Reporting    │  │   │  └────────────────┘  │
│  ├────────────────┤  │   │                      │
│  │Monitoring      │  │   │  ┌────────────────┐  │
│  │├─ Alerts       │  │   │  │Geospatial      │  │
│  │├─ Thresholds   │  │   │  │├─ PostGIS      │  │
│  │└─ Notifications│  │   │  │├─ Shapely      │  │
│  └────────────────┘  │   │  │└─ Leaflet      │  │
│                      │   │  └────────────────┘  │
└──────────────────────┘   └──────────────────────┘
              │                     │
              └──────────┬──────────┘
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                    DATA TIER                                 │
│  ┌──────────────────┐   ┌──────────────────────────────────┐ │
│  │  Primary DB      │   │  Cache & Message Queue          │ │
│  │  PostgreSQL 14+  │   │  ├─ Redis (Cache)               │ │
│  │  ├─ Entities     │   │  ├─ Celery Broker               │ │
│  │  ├─ Relationships│   │  └─ Real-time Pub/Sub           │ │
│  │  ├─ Patterns     │   │                                  │ │
│  │  ├─ Indicators   │   │  ┌──────────────────────────────┐ │
│  │  ├─ Reports      │   │  │ Search Index (Optional)      │ │
│  │  └─ PostGIS      │   │  │ ├─ Elasticsearch             │ │
│  │     Extensions   │   │  │ └─ Advanced Queries          │ │
│  └──────────────────┘   └──────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

---

## Deployment Models

### Model 1: Development (All-in-One)
```
Developer Machine
├─ Django Dev Server (8000)
├─ PostgreSQL (5432)
├─ Redis (6379)
├─ Celery Worker
└─ Celery Beat

Good for: Development, testing, small teams
```

### Model 2: Production (Single Server)
```
Production Server
├─ Gunicorn (Django app server) → 8000-8010
├─ Nginx (reverse proxy) → 80/443
├─ PostgreSQL 14 + PostGIS → 5432
├─ Redis (Cluster) → 6379
├─ Celery Workers (4-8) → async
└─ Celery Beat → scheduler
```

### Model 3: Production (Distributed)
```
Load Balancer
├─ App Servers (n1, n2, n3)
│  └─ Gunicorn (multiple workers)
├─ Message Queue
│  └─ RabbitMQ / Redis Cluster
├─ Data Layer
│  ├─ PostgreSQL Cluster
│  ├─ PostGIS Extensions
│  └─ Redis Sentinel
├─ Background Jobs
│  └─ Celery Worker Pool
└─ Monitoring
   ├─ Prometheus
   ├─ Grafana
   └─ Sentry
```

---

## Deployment Steps

### Step 1: Server Setup
```bash
# Ubuntu 22.04 Server Setup
sudo apt-get update && sudo apt-get upgrade -y

# Install PostgreSQL 14 + PostGIS
sudo apt-get install postgresql postgresql-contrib postgis postgresql-14-postgis-3

# Install Redis
sudo apt-get install redis-server

# Install Python & Dependencies
sudo apt-get install python3.11 python3-venv python3-dev
sudo apt-get install gcc g++ make libpq-dev

# Install Nginx
sudo apt-get install nginx

# Install Gunicorn
pip install gunicorn

# Install Supervisor (for process management)
sudo apt-get install supervisor
```

### Step 2: Database Setup
```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE kdfgeoint_prod;
CREATE USER kdfgeoint WITH PASSWORD 'secure_password';
ALTER ROLE kdfgeoint SET client_encoding TO 'utf8';
ALTER ROLE kdfgeoint SET default_transaction_isolation TO 'read committed';
ALTER ROLE kdfgeoint SET default_transaction_deferrable TO on;
ALTER ROLE kdfgeoint SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE kdfgeoint_prod TO kdfgeoint;

# Enable PostGIS
\c kdfgeoint_prod
CREATE EXTENSION postgis;
```

### Step 3: Application Setup
```bash
# Clone repository
git clone <repo> /srv/kdfgeoint
cd /srv/kdfgeoint

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << EOF
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
DATABASE_URL=postgresql://kdfgeoint:password@localhost:5432/kdfgeoint_prod
REDIS_URL=redis://localhost:6379/0
EOF

# Load environment
source .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Create logs directory
mkdir -p /var/log/kdfgeoint
```

### Step 4: Nginx Configuration
```nginx
# /etc/nginx/sites-available/kdfgeoint
upstream kdfgeoint {
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    client_max_body_size 50M;
    
    location /static/ {
        alias /srv/kdfgeoint/static/;
        expires 30d;
    }
    
    location /media/ {
        alias /srv/kdfgeoint/media/;
    }
    
    location / {
        proxy_pass http://kdfgeoint;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # WebSocket support
    location /ws/ {
        proxy_pass http://kdfgeoint;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### Step 5: Supervisor Configuration
```ini
# /etc/supervisor/conf.d/kdfgeoint.conf

[program:kdfgeoint-gunicorn]
command=/srv/kdfgeoint/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:8001 \
    --timeout 60 \
    kdfgeoint.wsgi:application
directory=/srv/kdfgeoint
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/kdfgeoint/gunicorn.log

[program:kdfgeoint-celery]
command=/srv/kdfgeoint/venv/bin/celery \
    -A kdfgeoint worker \
    -l info \
    --concurrency=4
directory=/srv/kdfgeoint
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/kdfgeoint/celery.log

[program:kdfgeoint-beat]
command=/srv/kdfgeoint/venv/bin/celery \
    -A kdfgeoint beat \
    -l info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler
directory=/srv/kdfgeoint
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/kdfgeoint/celery-beat.log
```

### Step 6: SSL Certificate (Let's Encrypt)
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
```

### Step 7: Start Services
```bash
# Reload supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start all

# Enable and restart Nginx
sudo systemctl enable nginx
sudo systemctl restart nginx
```

---

## Performance Optimization

### Database Optimization
```sql
-- Create indexes
CREATE INDEX idx_entity_threat_level ON intelligence_entity(threat_level);
CREATE INDEX idx_relationship_type ON intelligence_relationship(relationship_type);
CREATE INDEX idx_pattern_risk ON intelligence_pattern(risk_assessment);

-- Enable statistics
ANALYZE intelligence_entity;
ANALYZE intelligence_relationship;

-- Vacuum maintenance
VACUUM FULL intelligence_entity;
```

### Caching Strategy
```python
# Cache entity queries
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # 5 minutes
def get_entities(request):
    return Entity.objects.all()
```

### Query Optimization
```python
# Use select_related and prefetch_related
entities = Entity.objects.prefetch_related(
    'sources',
    'outgoing_relationships__target_entity',
    'patterns'
).filter(threat_level__in=['high', 'critical'])
```

---

## Monitoring & Logging

### Sentry Configuration
```python
# settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="https://your-sentry-dsn@sentry.io/project-id",
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    send_default_pii=False
)
```

### Prometheus Metrics
```bash
# Install prometheus exporter
pip install django-prometheus

# Add to INSTALLED_APPS
INSTALLED_APPS += ['django_prometheus']

# Metrics endpoint: /metrics/
```

### Log Aggregation
```python
# Structured logging
import structlog

logger = structlog.get_logger()

logger.info(
    "entity_threat_analyzed",
    entity_id=str(entity.id),
    threat_level=threat_level,
    threat_score=threat_score
)
```

---

## Security Hardening

### Django Security Settings
```python
# Production settings
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com']
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
X_FRAME_OPTIONS = 'DENY'
```

### Web Application Firewall
```bash
# ModSecurity (optional)
sudo apt-get install libapache2-mod-security2
sudo a2enmod security2
```

### Backup Strategy
```bash
#!/bin/bash
# /usr/local/bin/backup-kdfgeoint.sh

BACKUP_DIR="/backups/kdfgeoint"
DB_NAME="kdfgeoint_prod"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump $DB_NAME | gzip > $BACKUP_DIR/db_$TIMESTAMP.sql.gz

# Media backup
tar -czf $BACKUP_DIR/media_$TIMESTAMP.tar.gz /srv/kdfgeoint/media/

# Keep only last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete
```

---

## Scaling Considerations

### Horizontal Scaling
```
Load Balancer
├─ App Server 1 (Gunicorn x4)
├─ App Server 2 (Gunicorn x4)
└─ App Server 3 (Gunicorn x4)

PostgreSQL Cluster (Primary + Replicas)
Redis Cluster (Sharded)
Celery Worker Pool (Distributed)
```

### Performance Targets
- API Response Time: < 200ms (95th percentile)
- WebSocket Message Latency: < 100ms
- Pattern Detection: Completes within 1 minute for 10K entities
- Threat Analysis: Completes within 2 seconds per entity

---

## Disaster Recovery

### RTO/RPO Targets
- **RTO** (Recovery Time Objective): 1 hour
- **RPO** (Recovery Point Objective): 15 minutes

### Backup Schedule
- Full: Daily at 2 AM
- Incremental: Every 4 hours
- Off-site replication: Daily

---

This architecture provides enterprise-grade reliability, scalability, and security for your ArcGIS AllSource platform.
