# QS Mail - Docker Setup

# Api Docs : http://18.209.49.84/api/docs

A simple Docker Compose setup for QS Mail application with FastAPI backend, React frontend, and Nginx proxy.

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI application with health route
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile          # Backend Docker configuration
│   └── .dockerignore       # Backend Docker ignore file
├── client/
│   ├── (React app files)   # Frontend React application
│   ├── Dockerfile          # Frontend Docker configuration
│   ├── nginx.conf          # Frontend Nginx configuration
│   └── .dockerignore       # Frontend Docker ignore file
├── nginx/
│   └── nginx.conf          # Main Nginx proxy configuration
└── docker-compose.yml      # Docker Compose configuration
```

## Services

- **Backend**: FastAPI application running on port 8000
- **Frontend**: React application served by Nginx on port 3000
- **Nginx Proxy**: Main proxy server on port 80

## API Routes

- `GET /api/health` - Health check endpoint
- `GET /api` - Root endpoint

## Usage

### Build and start all services:
```bash
docker-compose up --build
```

### Start services in detached mode:
```bash
docker-compose up -d
```

### Stop services:
```bash
docker-compose down
```

### View logs:
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend
docker-compose logs nginx
```

## Access Points

- **Main Application**: http://localhost
- **Backend API**: http://localhost/api/ or http://localhost:8000
- **Health Check**: http://localhost/health
- **Frontend Only**: http://localhost:3000

## Development

For development, you can also run individual services:

```bash
# Backend only
docker-compose up backend

# Frontend only  
docker-compose up frontend
```

## Network

All services communicate through a custom Docker network `qs-mail-network` for better isolation and communication.
