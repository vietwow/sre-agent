#!/bin/bash

# SRE Multi-Agent System - Setup Script
# This script sets up the complete development environment

set -e  # Exit on error

echo "======================================"
echo "SRE Multi-Agent System Setup"
echo "======================================"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check Python version
print_info "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2 | cut -d '.' -f 1,2)
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    print_error "Python $REQUIRED_VERSION or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

print_success "Python version $PYTHON_VERSION detected"

# Create virtual environment
print_info "Creating virtual environment..."
if [ -d "venv" ]; then
    print_info "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip --quiet
print_success "Pip upgraded"

# Install dependencies
print_info "Installing production dependencies..."
pip install -r requirements.txt --quiet
print_success "Production dependencies installed"

# Ask if user wants dev dependencies
read -p "Install development dependencies? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Installing development dependencies..."
    pip install -r requirements-dev.txt --quiet
    print_success "Development dependencies installed"
    
    # Setup pre-commit hooks
    print_info "Setting up pre-commit hooks..."
    pre-commit install
    print_success "Pre-commit hooks installed"
fi

# Create .env file if it doesn't exist
if [ -f ".env" ]; then
    print_info ".env file already exists. Skipping..."
else
    print_info "Creating .env file from template..."
    cp env.example .env
    print_success ".env file created"
    print_info "Please edit .env and add your API keys"
fi

# Create necessary directories
print_info "Creating necessary directories..."
mkdir -p logs
mkdir -p workspace
print_success "Directories created"

# Summary
echo ""
echo "======================================"
echo "Setup Complete! 🎉"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Edit .env file with your credentials:"
echo "   nano .env"
echo ""
echo "3. Validate configuration:"
echo "   python -m src.main validate"
echo ""
echo "4. Run in interactive mode:"
echo "   python -m src.main --interactive"
echo ""
echo "Or use Make commands:"
echo "   make validate"
echo "   make run"
echo ""
echo "For more information, see:"
echo "- README.md"
echo "- QUICKSTART.md"
echo "- ARCHITECTURE.md"
echo ""
print_success "Happy troubleshooting! 🚀"

