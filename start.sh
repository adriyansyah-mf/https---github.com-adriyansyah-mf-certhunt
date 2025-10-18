#!/bin/bash

# CertHunt Quick Start Script

echo "================================"
echo "  CertHunt - Quick Start"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env

    # Generate a secure SECRET_KEY
    if command -v openssl &> /dev/null; then
        SECRET_KEY=$(openssl rand -hex 32)
        # Update SECRET_KEY in .env (works on both Linux and macOS)
        if [[ "$OSTYPE" == "darwin"* ]]; then
            sed -i '' "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
        else
            sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
        fi
        echo "✅ Generated secure SECRET_KEY"
    else
        echo "⚠️  Could not generate SECRET_KEY automatically (openssl not found)"
        echo "   Please update SECRET_KEY in .env manually"
    fi
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🚀 Starting CertHunt services..."
echo ""

# Start services
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "📊 Checking service status..."
docker-compose ps

echo ""
echo "================================"
echo "  CertHunt is now running!"
echo "================================"
echo ""
echo "🌐 Frontend:  http://localhost:3000"
echo "🔌 Backend:   http://localhost:8000"
echo "📚 API Docs:  http://localhost:8000/docs"
echo ""
echo "Useful commands:"
echo "  docker-compose logs -f           # View all logs"
echo "  docker-compose logs -f backend   # View backend logs"
echo "  docker-compose logs -f worker    # View worker logs"
echo "  docker-compose down              # Stop all services"
echo ""
echo "For more information, see README.md"
echo ""
