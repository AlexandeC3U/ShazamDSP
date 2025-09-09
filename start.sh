#!/bin/bash

# Shazam Clone - Quick Start Script
# This script starts the complete Shazam clone system using Docker Compose

echo "🎵 Starting Shazam Clone Music Recognition System..."
echo "=================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed."
    exit 1
fi

echo "📦 Pulling latest images..."
docker-compose pull

echo "🚀 Starting services..."
docker-compose up -d

echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are healthy
echo "🔍 Checking service health..."
if docker-compose ps | grep -q "unhealthy\|Exit"; then
    echo "⚠️  Warning: Some services may not be healthy. Check with: docker-compose ps"
else
    echo "✅ All services appear to be running"
fi

# Initialize database
echo "🗄️  Initializing database..."
docker-compose exec -T api python cli.py init-db

echo ""
echo "🎉 Shazam Clone is now running!"
echo "================================"
echo ""
echo "📱 Frontend:     http://localhost:3000"
echo "🔌 API:          http://localhost:8000"
echo "📚 API Docs:     http://localhost:8000/docs"
echo "🏥 Health:       http://localhost:8000/health"
echo ""
echo "🎵 To add songs:"
echo "   - Use the web interface at http://localhost:3000"
echo "   - Or use CLI: docker-compose exec api python cli.py --help"
echo ""
echo "🔧 Useful commands:"
echo "   - View logs:     docker-compose logs -f"
echo "   - Stop system:   docker-compose down"
echo "   - View status:   docker-compose ps"
echo ""
echo "Happy music recognition! 🎶"
