# Doc2HPO - Document to Human Phenotype Ontology Converter

🏥 A dockerized web application that processes medical documents and extracts Human Phenotype Ontology (HPO) terms, optimized for **Raspberry Pi 5**.

## 🚀 Features

- **Document Processing**: Supports PDF, DOCX, and TXT files
- **Medical Term Extraction**: Identifies potential HPO-related terms from documents  
- **Multilingual Support**: English and Spanish medical terminology extraction
- **Web Interface**: User-friendly upload and processing interface
- **REST API**: Programmatic access for integration
- **Docker Ready**: Fully containerized for easy deployment
- **Raspberry Pi 5 Optimized**: ARM64 compatible with resource constraints
- **Production Ready**: Includes nginx reverse proxy configuration

## 🔧 Prerequisites for Raspberry Pi 5

1. **Raspberry Pi OS (64-bit)** - Bookworm or later recommended
2. **Docker & Docker Compose** installed
3. **At least 4GB RAM** recommended
4. **Sufficient storage** for documents and containers

### Install Docker on Raspberry Pi 5

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install docker-compose-plugin

# Reboot to apply group changes
sudo reboot
```

## 📦 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/xukrutdonut/doc2hpo.git
cd doc2hpo
```

### 2. Basic Deployment

```bash
# Build and start the application
docker-compose up -d

# Check if containers are running
docker-compose ps

# View logs
docker-compose logs -f doc2hpo
```

The application will be available at `http://your-pi-ip:5000`

### 3. Production Deployment (with nginx)

```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d

# The application will be available at http://your-pi-ip
```

## 🖥️ Usage

### Web Interface

1. Open your browser and navigate to `http://your-raspberry-pi-ip:5000`
2. Upload a document (PDF, DOCX, or TXT) in English or Spanish
3. Click "Process Document"
4. View extracted medical terms and document analysis

**Supported Languages:**
- English medical terminology
- Spanish medical terminology (terminología médica en español)

### REST API

```bash
# Upload and process a document
curl -X POST \
  -F "file=@your-document.pdf" \
  http://your-pi-ip:5000/api/process

# Health check
curl http://your-pi-ip:5000/health
```

## 📁 Project Structure

```
doc2hpo/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image configuration
├── docker-compose.yml    # Container orchestration
├── nginx.conf           # nginx configuration for production
├── README.md            # This file
├── uploads/             # Document upload directory (created automatically)
└── data/               # Future HPO ontology data files
```

## ⚙️ Configuration

### Environment Variables

- `PORT`: Application port (default: 5000)
- `DEBUG`: Enable debug mode (default: false)

### Volume Mounts

- `./uploads:/app/uploads` - Temporary file storage
- `./data:/app/data` - HPO ontology data (future use)

## 🔧 Raspberry Pi 5 Optimizations

### Resource Limits
The docker-compose.yml includes resource constraints optimized for Pi 5:
- Memory limit: 1GB
- CPU limit: 2 cores
- Memory reservation: 512MB
- CPU reservation: 0.5 cores

### Performance Tips

1. **Use fast SD card** (Class 10 or better) or SSD
2. **Ensure adequate cooling** for sustained performance
3. **Monitor resources** with `docker stats`
4. **Limit concurrent uploads** for stability

## 🛠️ Development

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run in development mode
export DEBUG=true
python app.py
```

### Building for ARM64

```bash
# Build specifically for ARM64 (Pi 5 architecture)
docker buildx build --platform linux/arm64 -t doc2hpo:arm64 .

# Or use the standard build (will detect Pi architecture automatically)
docker build -t doc2hpo .
```

## 📊 Monitoring

### Container Health

```bash
# Check container status
docker-compose ps

# View detailed container stats
docker stats doc2hpo-app

# Check health status
curl http://localhost:5000/health
```

### Logs

```bash
# View application logs
docker-compose logs -f doc2hpo

# View nginx logs (if using production profile)
docker-compose logs -f nginx
```

## 🚨 Troubleshooting

### Common Issues

1. **Out of memory errors**:
   ```bash
   # Increase swap space
   sudo dphys-swapfile swapoff
   sudo nano /etc/dphys-swapfile  # Set CONF_SWAPSIZE=2048
   sudo dphys-swapfile swapon
   ```

2. **Port already in use**:
   ```bash
   # Check what's using the port
   sudo lsof -i :5000
   
   # Stop conflicting services or change port in docker-compose.yml
   ```

3. **Build failures**:
   ```bash
   # Clear Docker cache and rebuild
   docker system prune -a
   docker-compose build --no-cache
   ```

### Performance Issues

- Reduce worker count in Dockerfile if experiencing memory issues
- Use `docker stats` to monitor resource usage
- Consider adding swap space for large document processing

## 🔄 Updates

```bash
# Pull latest changes
git pull origin main

# Rebuild and restart containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test on Raspberry Pi 5 if possible
5. Submit a pull request

## 📄 License

This project is open source. Please check the LICENSE file for details.

## 🔗 Links

- [Human Phenotype Ontology](https://hpo.jax.org/)
- [Docker for Raspberry Pi](https://docs.docker.com/engine/install/debian/)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

Made with ❤️ for Raspberry Pi 5 🍓