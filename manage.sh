#!/bin/bash

# Doc2HPO Management Script for Raspberry Pi 5
# This script helps manage the doc2hpo Docker containers

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

show_help() {
    echo "Doc2HPO Management Script for Raspberry Pi 5"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  start         Start the application in development mode"
    echo "  start-prod    Start with nginx reverse proxy (production)"
    echo "  stop          Stop all containers"
    echo "  restart       Restart all containers"
    echo "  build         Build the Docker image"
    echo "  logs          Show application logs"
    echo "  status        Show container status"
    echo "  health        Check application health"
    echo "  update        Pull latest code and rebuild"
    echo "  clean         Remove containers and images"
    echo "  monitor       Show real-time container stats"
    echo "  help          Show this help message"
    echo ""
}

check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed or not in PATH"
        exit 1
    fi

    if ! docker info &> /dev/null; then
        print_error "Docker daemon is not running or user doesn't have permission"
        print_warning "Try: sudo systemctl start docker"
        print_warning "Or add user to docker group: sudo usermod -aG docker \$USER"
        exit 1
    fi
}

start_app() {
    print_status "Starting doc2hpo in development mode..."
    docker-compose up -d doc2hpo
    print_success "Application started on port 5000"
    print_status "Access at: http://$(hostname -I | awk '{print $1}'):5000"
}

start_production() {
    print_status "Starting doc2hpo with nginx (production mode)..."
    docker-compose --profile production up -d
    print_success "Application started with nginx reverse proxy"
    print_status "Access at: http://$(hostname -I | awk '{print $1}')"
}

stop_app() {
    print_status "Stopping all doc2hpo containers..."
    docker-compose --profile production down
    print_success "All containers stopped"
}

restart_app() {
    print_status "Restarting doc2hpo..."
    docker-compose restart
    print_success "Application restarted"
}

build_app() {
    print_status "Building doc2hpo Docker image..."
    docker-compose build --no-cache
    print_success "Image built successfully"
}

show_logs() {
    print_status "Showing doc2hpo logs (Press Ctrl+C to exit)..."
    docker-compose logs -f doc2hpo
}

show_status() {
    print_status "Container status:"
    docker-compose ps
    echo ""
    print_status "Disk usage:"
    docker system df
}

check_health() {
    print_status "Checking application health..."
    
    if curl -f http://localhost:5000/health &>/dev/null; then
        print_success "Application is healthy"
    else
        print_error "Application health check failed"
        print_status "Container status:"
        docker-compose ps
    fi
}

update_app() {
    print_status "Updating doc2hpo..."
    
    # Pull latest code
    git pull origin main
    
    # Stop containers
    docker-compose down
    
    # Build new image
    docker-compose build --no-cache
    
    # Start containers
    docker-compose up -d
    
    print_success "Update completed"
}

clean_app() {
    print_warning "This will remove all doc2hpo containers and images"
    read -p "Are you sure? (y/N) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_status "Cleaning up..."
        docker-compose down --rmi all --volumes --remove-orphans
        docker system prune -f
        print_success "Cleanup completed"
    else
        print_status "Cleanup cancelled"
    fi
}

monitor_app() {
    print_status "Real-time container monitoring (Press Ctrl+C to exit)..."
    docker stats $(docker-compose ps -q)
}

# Check if Docker is available
check_docker

# Process command
case "${1:-help}" in
    start)
        start_app
        ;;
    start-prod)
        start_production
        ;;
    stop)
        stop_app
        ;;
    restart)
        restart_app
        ;;
    build)
        build_app
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    health)
        check_health
        ;;
    update)
        update_app
        ;;
    clean)
        clean_app
        ;;
    monitor)
        monitor_app
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac