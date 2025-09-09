# 🚀 Shazam Clone - Deployment Guide

Complete guide for deploying the Shazam Clone music recognition system using Docker Compose.

## 📋 Prerequisites

- **Docker** 20.10+ and **Docker Compose** 2.0+
- **Git** for cloning the repository
- **4GB RAM** minimum (8GB recommended)
- **10GB disk space** for containers and data

## 🏃‍♂️ Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd Shazam
```

### 2. Start All Services
```bash
# Start the complete stack
docker-compose up -d

# Or start without the production nginx (development)
docker-compose up -d redis postgres api frontend
```

### 3. Initialize the Database
```bash
# Wait for services to be healthy, then initialize
docker-compose exec api python cli.py init-db
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Production (with nginx)**: http://localhost

## 🐳 Docker Services

### Core Services

| Service | Port | Description |
|---------|------|-------------|
| **frontend** | 3000:80 | React UI with nginx |
| **api** | 8000:8000 | Python FastAPI backend |
| **redis** | 6379:6379 | Hash index storage |
| **postgres** | 5432:5432 | Song metadata database |

### Optional Services

| Service | Port | Description | Profile |
|---------|------|-------------|---------|
| **nginx** | 80:80, 443:443 | Production load balancer | production |

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
POSTGRES_DB=shazam_clone
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password

# Redis Configuration
REDIS_PASSWORD=your_redis_password

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# Audio Processing
SAMPLE_RATE=22050
MAX_UPLOAD_SIZE=31457280  # 30MB
MAX_AUDIO_DURATION=30

# Frontend Configuration
REACT_APP_API_URL=http://localhost:8000/api
```

### Production Deployment

For production with SSL and load balancing:

```bash
# Start with production profile
docker-compose --profile production up -d

# Or specify services explicitly
docker-compose up -d redis postgres api frontend nginx
```

## 📊 Health Checks & Monitoring

### Service Health
```bash
# Check all service status
docker-compose ps

# Check specific service logs
docker-compose logs -f api
docker-compose logs -f frontend

# Check health endpoints
curl http://localhost:8000/health
curl http://localhost:3000/health
```

### System Statistics
- Access the Statistics tab in the frontend
- Or use the API: `GET http://localhost:8000/api/stats`

## 🎵 Adding Songs

### Via Web Interface
1. Open http://localhost:3000
2. Go to "Library" tab
3. Click "Add Song" button
4. Upload audio file with metadata

### Via CLI
```bash
# Index a single song
docker-compose exec api python cli.py index-file \
    /path/to/song.mp3 \
    --title "Song Title" \
    --artist "Artist Name"

# Batch index a directory
docker-compose exec api python cli.py batch-index \
    /path/to/music/directory
```

## 🔍 Recognition Testing

### Via Web Interface
1. Go to "Recognize" tab
2. Either record audio or upload a file
3. Click "Recognize Song"

### Via API
```bash
curl -X POST "http://localhost:8000/api/recognize" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@test_audio.mp3"
```

## 📈 Scaling & Performance

### Horizontal Scaling
```yaml
# In docker-compose.yml
api:
  deploy:
    replicas: 3
  # ... other config
```

### Resource Limits
```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '0.5'
          memory: 512M
```

### Database Optimization
```bash
# Redis memory optimization
docker-compose exec redis redis-cli CONFIG SET maxmemory 1gb
docker-compose exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru

# PostgreSQL tuning
docker-compose exec postgres psql -U postgres -c "
  ALTER SYSTEM SET shared_buffers = '256MB';
  ALTER SYSTEM SET effective_cache_size = '1GB';
  SELECT pg_reload_conf();
"
```

## 🔒 Security

### Production Security
- Change default passwords
- Enable SSL certificates
- Configure firewall rules
- Use environment variables for secrets

### SSL Configuration
```bash
# Generate self-signed certificate for testing
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout nginx/ssl/key.pem \
    -out nginx/ssl/cert.pem
```

## 🧹 Maintenance

### Backup Data
```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U postgres shazam_clone > backup.sql

# Backup Redis
docker-compose exec redis redis-cli SAVE
docker cp shazam_redis:/data/dump.rdb ./redis-backup.rdb
```

### Update Services
```bash
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build

# Clean up old images
docker image prune -f
```

### Log Management
```bash
# Rotate logs
docker-compose exec nginx nginx -s reopen

# Clean up old logs
docker system prune -f --volumes
```

## 🐛 Troubleshooting

### Common Issues

**Services won't start:**
```bash
# Check system resources
docker system df
docker stats

# Check service dependencies
docker-compose logs redis
docker-compose logs postgres
```

**Database connection errors:**
```bash
# Verify database is ready
docker-compose exec postgres pg_isready -U postgres

# Check connection from API
docker-compose exec api python -c "
from database import get_metadata_manager
print(get_metadata_manager().get_stats())
"
```

**Frontend can't reach API:**
```bash
# Check network connectivity
docker-compose exec frontend curl http://api:8000/health

# Verify environment variables
docker-compose exec frontend printenv | grep REACT_APP
```

### Performance Issues
```bash
# Check resource usage
docker stats

# Monitor Redis memory
docker-compose exec redis redis-cli INFO memory

# Check PostgreSQL performance
docker-compose exec postgres psql -U postgres -c "
  SELECT query, calls, total_time, mean_time 
  FROM pg_stat_statements 
  ORDER BY total_time DESC LIMIT 10;
"
```

## 📝 Development Mode

For development with hot reloading:

```bash
# Start only infrastructure
docker-compose up -d redis postgres

# Run API locally
cd backend
pip install -r requirements.txt
python main.py

# Run frontend locally
cd frontend
npm install
npm start
```

## 🎯 Production Checklist

- [ ] Change default passwords
- [ ] Configure SSL certificates
- [ ] Set up monitoring and alerting
- [ ] Configure log rotation
- [ ] Set up automated backups
- [ ] Configure firewall rules
- [ ] Test disaster recovery
- [ ] Monitor resource usage
- [ ] Set up health checks
- [ ] Configure rate limiting

---

## 🆘 Support

For issues and questions:
1. Check the logs: `docker-compose logs`
2. Verify service health: `docker-compose ps`
3. Test API endpoints: `curl http://localhost:8000/health`
4. Check system resources: `docker stats`

Happy music recognition! 🎵
