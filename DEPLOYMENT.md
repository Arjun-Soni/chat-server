# Deployment Guide

This guide covers deploying Chat Server to various environments.

## Prerequisites

- Docker and Docker Compose installed
- PostgreSQL database access
- Domain name (for production)
- SSL certificate (for production)

## Docker Compose (Development/Staging)

### Quick Start

```bash
docker-compose up -d
```

Access the application at `http://localhost:8000`

### Stop Services

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f app
```

### Rebuild After Code Changes

```bash
docker-compose up -d --build
```

## Docker (Production)

### Build Image

```bash
docker build -t chatserver:1.0.0 .
```

### Run Container

```bash
docker run -d \
  --name chat-server \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql+asyncpg://user:password@db_host:5432/chatdb" \
  -e DEBUG="false" \
  -e LOG_LEVEL="INFO" \
  chatserver:1.0.0
```

### Check Container Status

```bash
docker ps
docker logs chat-server
```

### Stop Container

```bash
docker stop chat-server
docker rm chat-server
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster running
- kubectl configured
- PostgreSQL service available

### Create Deployment Manifest

Create `k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chat-server
  labels:
    app: chat-server
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chat-server
  template:
    metadata:
      labels:
        app: chat-server
    spec:
      containers:
      - name: chat-server
        image: chatserver:1.0.0
        imagePullPolicy: Always
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: url
        - name: DEBUG
          value: "false"
        - name: LOG_LEVEL
          value: "INFO"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### Deploy

```bash
kubectl apply -f k8s/deployment.yaml
kubectl expose deployment chat-server --type=LoadBalancer --port=8000
```

## Heroku Deployment

### Prerequisites

- Heroku account
- Heroku CLI installed

### Setup

```bash
heroku login
heroku create your-app-name
```

### Configure Environment

```bash
heroku config:set DATABASE_URL=postgresql://user:pass@host:5432/db
heroku config:set DEBUG=false
```

### Deploy

```bash
git push heroku main
```

### View Logs

```bash
heroku logs --tail
```

## AWS Deployment (ECS)

### Create Task Definition

```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

### Create Service

```bash
aws ecs create-service \
  --cluster production \
  --service-name chat-server \
  --task-definition chat-server:1 \
  --desired-count 3
```

## Nginx Reverse Proxy Configuration

```nginx
upstream chat_server {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.example.com;

    client_max_body_size 100M;

    location / {
        proxy_pass http://chat_server;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
    }

    # SSL Configuration
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
}
```

## Environment Variables

### Development

```bash
DEBUG=true
LOG_LEVEL=DEBUG
DATABASE_URL=sqlite+aiosqlite:///./chat.db
```

### Production

```bash
DEBUG=false
LOG_LEVEL=INFO
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/chatdb
HOST=0.0.0.0
PORT=8000
```

## Database Migrations

### SQLAlchemy Auto-Create

Tables are created automatically on startup via:

```python
async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
```

For production, consider using Alembic for schema migrations.

## Monitoring

### Health Check

```bash
curl http://localhost:8000/api/health
```

### API Documentation

Available at `http://localhost:8000/docs`

### Logs

Monitor JSON-formatted structured logs:

```bash
tail -f app.log | jq .
```

## Scaling Considerations

### Horizontal Scaling

- Use load balancer (nginx, HAProxy)
- Multiple application instances
- Shared PostgreSQL database
- Redis for optional caching

### Vertical Scaling

- Increase container resources
- Optimize database queries
- Enable connection pooling (already done)

### Performance Tuning

```python
# In config.py
pool_size=20  # Increase for more connections
max_overflow=40  # Overflow connections
```

## Backup Strategy

### Database Backup

```bash
pg_dump -h host -U user -d chatdb > backup.sql
```

### Restore

```bash
psql -h host -U user -d chatdb < backup.sql
```

## Rollback Procedure

1. Keep previous version image
2. Roll back to previous tag
3. Restart container with old version
4. Monitor logs for issues

## Troubleshooting

### Connection Refused

- Check if app is running
- Verify database connectivity
- Check firewall rules

### High Memory Usage

- Check for connection leaks
- Monitor database queries
- Review logging verbosity

### Slow Performance

- Profile with Python profilers
- Check database query performance
- Review network latency
- Consider caching strategies

## Security Checklist

- [ ] Set `DEBUG=false` in production
- [ ] Use HTTPS with valid certificates
- [ ] Set strong database passwords
- [ ] Use environment variables for secrets
- [ ] Enable CORS only for trusted origins
- [ ] Regular security updates
- [ ] Monitor and rotate logs
- [ ] Use secrets management (Vault, AWS Secrets)
- [ ] Implement rate limiting
- [ ] Regular database backups
