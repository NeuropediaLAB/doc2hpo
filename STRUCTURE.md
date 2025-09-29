# Doc2HPO Project Structure Summary

This document provides an overview of the dockerized doc2hpo project structure optimized for Raspberry Pi 5.

## 📁 Project Files

### Core Application
- `app.py` - Main Flask application with document processing and web interface
- `requirements.txt` - Python dependencies optimized for Pi 5
- `test_core.py` - Core functionality tests (no external dependencies required)

### Docker Configuration  
- `Dockerfile` - Multi-stage build optimized for ARM64 (Pi 5 architecture)
- `docker-compose.yml` - Production deployment configuration
- `docker-compose.dev.yml` - Development override configuration
- `nginx.conf` - nginx reverse proxy configuration for production

### Management & Documentation
- `manage.sh` - Shell script for easy container management on Pi 5
- `README.md` - Comprehensive setup and usage guide
- `.env.example` - Environment variables template
- `.gitignore` - Git ignore rules for the project
- `STRUCTURE.md` - This file

## 🚀 Key Features for Raspberry Pi 5

### Performance Optimizations
- ARM64 compatible base images
- Resource limits configured for Pi 5 (1GB RAM, 2 CPU cores)
- Minimal system dependencies to reduce build time
- Multi-stage Docker builds for smaller images

### Document Processing
- Supports PDF, DOCX, and TXT files
- Medical term extraction using regex patterns
- HPO-focused terminology detection
- Web interface for easy document upload

### Production Ready
- nginx reverse proxy for load balancing
- Health checks and monitoring
- Automatic restart policies
- SSL/TLS ready configuration

### Development Friendly
- Hot-reload development configuration
- Comprehensive test suite
- Easy management scripts
- Detailed logging and error handling

## 🔧 Usage Quick Reference

```bash
# Start development server
./manage.sh start

# Start production with nginx
./manage.sh start-prod

# Run core functionality tests
python test_core.py

# Monitor containers
./manage.sh monitor

# View logs
./manage.sh logs

# Stop all services
./manage.sh stop
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐
│     nginx       │────│    doc2hpo      │
│  (port 80/443)  │    │   (port 5000)   │
└─────────────────┘    └─────────────────┘
         │                       │
         │                       │
    ┌─────────┐              ┌─────────┐
    │   SSL   │              │ Uploads │
    │  Certs  │              │ Volume  │
    └─────────┘              └─────────┘
```

## 📊 Resource Requirements

### Minimum (Development)
- 2GB RAM
- 1 CPU core
- 4GB storage

### Recommended (Production)
- 4GB RAM  
- 2 CPU cores
- 8GB storage
- Fast SD card (Class 10+) or SSD

## 🔍 Monitoring Points

- Application health: `http://localhost:5000/health`
- Container stats: `docker stats`
- Logs: `docker-compose logs -f`
- Resource usage: `./manage.sh monitor`

## 🛠️ Customization

### Environment Variables
See `.env.example` for configurable options including:
- PORT, DEBUG, FLASK_ENV
- Memory and CPU limits
- nginx configuration

### Adding New Document Types
Extend the `extract_text_from_*` functions in `app.py` to support additional file formats.

### HPO Integration
Replace the simple regex patterns in `extract_medical_terms()` with actual HPO ontology lookups for production use.

---

This structure provides a solid foundation for running doc2hpo on Raspberry Pi 5 with Docker, balancing functionality, performance, and ease of use.