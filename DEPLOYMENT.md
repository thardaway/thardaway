# Deployment Guide - RIRM Dashboard

This guide covers various deployment options for the Requirements Information Risk Management Dashboard.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Databricks Apps Deployment](#databricks-apps-deployment)
4. [Databricks Notebook Deployment](#databricks-notebook-deployment)
5. [Production Server Deployment](#production-server-deployment)
6. [Docker Deployment](#docker-deployment)
7. [Environment Configuration](#environment-configuration)
8. [Database Setup](#database-setup)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required
- Python 3.8 or higher
- Databricks workspace
- Databricks SQL Warehouse
- Databricks Genie Space (configured)
- Personal Access Token with permissions:
  - SQL Warehouse access
  - Genie access
  - Delta table read/write

### Optional
- Docker (for containerized deployment)
- Git (for version control)
- Gunicorn (for production WSGI server)

## Local Development

### Step 1: Clone and Setup
```bash
# Clone repository
git clone <repository-url>
cd thardaway

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

Required environment variables:
```env
DATABRICKS_SERVER_HOSTNAME=your-workspace.cloud.databricks.com
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/abc123xyz
DATABRICKS_TOKEN=dapi1234567890abcdef
GENIE_SPACE_ID=01234567-89ab-cdef-0123-456789abcdef
DATABASE_NAME=rirm
```

### Step 3: Run Application
```bash
python app.py
```

Access at: `http://localhost:8050`

## Databricks Apps Deployment

Databricks Apps is the recommended deployment method for production.

### Step 1: Prepare Application
```bash
# Ensure all files are committed
git status
git add .
git commit -m "Prepare for Databricks Apps deployment"
```

### Step 2: Create Databricks App
1. Navigate to your Databricks workspace
2. Go to **Apps** section
3. Click **Create App**
4. Select **From Git**
5. Provide repository URL
6. Select branch (e.g., `main` or `claude/databricks-dashboard-genie-01SUAHSurbubGArecoEC8skG`)

### Step 3: Configure App
1. **Set Environment Variables**:
   - Add all variables from `.env`
   - Use Databricks Secrets for sensitive values

2. **Configure Resources**:
   - Set compute resources (recommended: 2 cores, 8GB RAM)
   - Configure SQL Warehouse connection
   - Enable auto-scaling if needed

3. **Set Entry Point**:
   ```
   app:server
   ```

### Step 4: Deploy
1. Click **Deploy**
2. Wait for build to complete
3. Access your app URL (provided by Databricks)

### Step 5: Monitor
- Check app logs for errors
- Monitor performance metrics
- Set up alerts for failures

## Databricks Notebook Deployment

Alternative deployment using Databricks notebooks.

### Step 1: Create Notebook
1. Create new Python notebook in Databricks
2. Name it: `RIRM_Dashboard`

### Step 2: Setup Cell
```python
# Cell 1: Install dependencies
%pip install dash==2.14.2 dash-bootstrap-components==1.5.0 plotly==5.18.0 databricks-sql-connector==3.0.1

# Restart Python kernel
dbutils.library.restartPython()
```

### Step 3: Upload Files
```python
# Cell 2: Upload project files to DBFS
# Use Databricks File Upload UI or:
dbutils.fs.cp("file:/path/to/local/app.py", "dbfs:/rirm/app.py")
dbutils.fs.cp("file:/path/to/local/config.py", "dbfs:/rirm/config.py")
# ... upload all files
```

### Step 4: Run Application
```python
# Cell 3: Set environment variables
import os
os.environ['DATABRICKS_SERVER_HOSTNAME'] = dbutils.secrets.get("rirm", "hostname")
os.environ['DATABRICKS_HTTP_PATH'] = dbutils.secrets.get("rirm", "http_path")
os.environ['DATABRICKS_TOKEN'] = dbutils.secrets.get("rirm", "token")
os.environ['GENIE_SPACE_ID'] = dbutils.secrets.get("rirm", "genie_space_id")

# Cell 4: Import and run
import sys
sys.path.append('/dbfs/rirm')
import app

# Run the app
app.app.run_server(host='0.0.0.0', port=8050, debug=False)
```

### Step 5: Access
- Use Databricks proxy URL to access the app
- Format: `https://<workspace-url>/driver-proxy/o/<org-id>/<cluster-id>/8050/`

## Production Server Deployment

Deploy to a dedicated server (AWS EC2, Azure VM, etc.).

### Step 1: Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.9 python3-pip python3-venv nginx -y

# Clone repository
git clone <repository-url> /opt/rirm
cd /opt/rirm
```

### Step 2: Application Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Configure environment
cp .env.example .env
nano .env  # Add production credentials
```

### Step 3: Create Systemd Service
```bash
sudo nano /etc/systemd/system/rirm.service
```

Add:
```ini
[Unit]
Description=RIRM Dashboard
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/rirm
Environment="PATH=/opt/rirm/venv/bin"
ExecStart=/opt/rirm/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:8050 app:server

[Install]
WantedBy=multi-user.target
```

### Step 4: Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/rirm
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/rirm /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: Start Service
```bash
sudo systemctl start rirm
sudo systemctl enable rirm
sudo systemctl status rirm
```

### Step 6: Setup SSL (Optional but Recommended)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Docker Deployment

Containerized deployment for portability.

### Step 1: Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port
EXPOSE 8050

# Run application
CMD ["gunicorn", "--workers", "4", "--bind", "0.0.0.0:8050", "app:server"]
```

### Step 2: Create docker-compose.yml
```yaml
version: '3.8'

services:
  rirm:
    build: .
    ports:
      - "8050:8050"
    env_file:
      - .env
    restart: unless-stopped
    volumes:
      - ./data:/app/data
```

### Step 3: Build and Run
```bash
# Build image
docker build -t rirm-dashboard .

# Run with docker-compose
docker-compose up -d

# Or run directly
docker run -d \
  --name rirm \
  -p 8050:8050 \
  --env-file .env \
  rirm-dashboard
```

### Step 4: Verify
```bash
docker ps
docker logs rirm
```

## Environment Configuration

### Development Environment
```env
DEBUG=True
HOST=0.0.0.0
PORT=8050
DATABASE_NAME=rirm_dev
```

### Production Environment
```env
DEBUG=False
HOST=0.0.0.0
PORT=8050
DATABASE_NAME=rirm_prod
WORKERS=4
```

### Using Databricks Secrets
Instead of `.env`, use Databricks Secrets:

```python
import os
from databricks import secrets

os.environ['DATABRICKS_TOKEN'] = secrets.get("rirm", "databricks_token")
os.environ['GENIE_SPACE_ID'] = secrets.get("rirm", "genie_space_id")
```

## Database Setup

### Option 1: Use Sample CSV Files
Default configuration - no additional setup needed.

### Option 2: Create Delta Tables

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS rirm;

-- Create requirements table
CREATE TABLE rirm.requirements (
  requirement_id STRING,
  program STRING,
  control_id STRING,
  control_name STRING,
  requirement_description STRING,
  evidence_type STRING,
  frequency STRING,
  application STRING,
  capability STRING
) USING DELTA;

-- Create programs table
CREATE TABLE rirm.programs (
  program_id STRING,
  program_name STRING,
  program_code STRING,
  description STRING,
  importance STRING,
  regulatory_body STRING
) USING DELTA;

-- Create applications table
CREATE TABLE rirm.applications (
  application_id STRING,
  application_name STRING,
  capability STRING,
  owner STRING,
  programs STRING,
  control_count INT
) USING DELTA;

-- Create issues table
CREATE TABLE rirm.issues (
  issue_id STRING,
  timestamp TIMESTAMP,
  issue_type STRING,
  description STRING,
  contact STRING,
  status STRING,
  priority STRING
) USING DELTA;

-- Create AI interaction log table
CREATE TABLE rirm.ai_interaction_log (
  timestamp TIMESTAMP,
  user STRING,
  question STRING,
  response STRING,
  error BOOLEAN,
  question_length INT,
  response_length INT,
  session_id STRING
) USING DELTA;
```

### Load Sample Data
```python
import pandas as pd

# Read CSV
df = pd.read_csv('data/sample_requirements.csv')

# Write to Delta
df.write.format("delta").mode("overwrite").saveAsTable("rirm.requirements")
```

### Update Application Configuration
```python
# In utils/data_loader.py, change:
def load_requirements_data(use_sample=False):  # Set to False
    # This will use Delta tables instead of CSV
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8050
lsof -i :8050

# Kill process
kill -9 <PID>
```

### Permission Denied
```bash
# Fix file permissions
chmod -R 755 /opt/rirm
chown -R www-data:www-data /opt/rirm
```

### Module Not Found
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Databricks Connection Failed
- Verify token is valid
- Check SQL Warehouse is running
- Confirm network connectivity
- Review firewall rules

### Genie Queries Not Working
- Verify Genie Space ID
- Check Genie Space has data sources
- Confirm token has Genie permissions
- Test Genie separately in Databricks UI

### Application Crashes
```bash
# Check logs
journalctl -u rirm -n 50

# Or for Docker
docker logs rirm --tail 50
```

## Monitoring and Maintenance

### Health Checks
Create a health check endpoint:

```python
@app.server.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200
```

### Logging
Configure logging in production:

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/rirm/app.log'),
        logging.StreamHandler()
    ]
)
```

### Backups
Regular backups of Delta tables:

```sql
-- Create backup
CREATE TABLE rirm.requirements_backup AS
SELECT * FROM rirm.requirements;
```

### Updates
```bash
# Pull latest code
git pull

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart service
sudo systemctl restart rirm
```

## Performance Tuning

### Gunicorn Workers
Calculate optimal workers:
```
workers = (2 × CPU_cores) + 1
```

### Caching
Enable Redis caching:
```python
import redis
from flask_caching import Cache

cache = Cache(app.server, config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_HOST': 'localhost',
    'CACHE_REDIS_PORT': 6379
})
```

### Database Optimization
- Use Delta table Z-ordering
- Partition large tables
- Optimize SQL Warehouse size

---

**For questions or issues, refer to the main [DOCUMENTATION.md](DOCUMENTATION.md) or contact the platform team.**
