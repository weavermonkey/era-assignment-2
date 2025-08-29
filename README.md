# Slide Color Assistant

AI-powered color palette generator for slide presentations.

## Quick Start (Local Development)

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd slide-color-assistant
   ```

2. Run with one command:
   ```bash
   docker-compose up --build
   ```

3. Access the app at http://localhost:8000

## Production Deployment (EC2/AWS)

### Option 1: Simple EC2 Deployment

1. **Launch EC2 Instance:**
   - Use Ubuntu 22.04 LTS
   - t3.medium or larger (2GB RAM minimum)
   - Security Group: Allow HTTP (port 80) and SSH (port 22)

2. **Connect and Install Docker:**
   ```bash
   ssh ubuntu@your-ec2-ip
   sudo apt update
   sudo apt install -y docker.io docker-compose
   sudo usermod -aG docker ubuntu
   newgrp docker
   ```

3. **Deploy Application:**
   ```bash
   git clone <repo-url>
   cd slide-color-assistant
   ENVIRONMENT=production PORT=80 docker-compose up --build -d
   ```

4. **Access at:** http://your-ec2-public-ip

### Option 2: One-Command Deployment Script

1. **Clone and deploy:**
   ```bash
   git clone <repo-url>
   cd slide-color-assistant
   ./deploy.sh
   ```

2. **Access at:** http://your-server-ip

### Option 3: Docker Swarm (Multi-Instance)

1. **Initialize Swarm:**
   ```bash
   docker swarm init
   ```

2. **Deploy Stack:**
   ```bash
   docker stack deploy -c docker-compose.yml slide-color-assistant
   ```

### Option 4: Kubernetes

1. **Create deployment:**
   ```bash
   kubectl apply -f k8s-deployment.yaml
   kubectl apply -f k8s-service.yaml
   ```

## Environment Variables

- `ENVIRONMENT`: Set to `production` for production mode
- `PORT`: External port (default: 8000, use 80 for production)

## API Endpoints

- `GET /` - Web interface
- `GET /health` - Health check
- `POST /analyze` - Color analysis (JSON)
- `POST /preview` - Preview generation (PNG)

## Features

- **Color Extraction**: KMeans clustering for dominant colors
- **AI Integration**: Colormind API with vibe-specific fallbacks
- **Vibe Selection**: Gen-Z, Steampunk, Faux palettes
- **WCAG Compliance**: Accessibility-focused text color suggestions
- **Preview Generation**: Professional slide previews
- **Docker Ready**: Single command deployment

## Development

The application uses `uv` for dependency management and runs entirely in Docker. No local Python installation required!
