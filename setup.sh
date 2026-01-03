#!/bin/bash

# Rental Alert Bot NL - Setup Script
# This script helps you set up the bot quickly

set -e

echo "🏠 Rental Alert Bot NL - Setup"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version found"
echo ""

# Check PostgreSQL
echo "Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "✓ PostgreSQL is installed"
else
    echo "⚠ PostgreSQL not found. Please install it:"
    echo "  Ubuntu/Debian: sudo apt install postgresql"
    echo "  macOS: brew install postgresql"
    exit 1
fi
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check if .env exists
if [ -f .env ]; then
    echo "✓ .env file already exists"
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠ Please edit .env and add your credentials!"
    echo ""
    read -p "Press Enter to open .env in nano editor (or Ctrl+C to skip)..."
    nano .env || true
fi
echo ""

# Database setup
echo "Setting up database..."
read -p "Enter PostgreSQL username (default: postgres): " db_user
db_user=${db_user:-postgres}

read -p "Enter database name (default: rental_alert_bot): " db_name
db_name=${db_name:-rental_alert_bot}

echo "Creating database $db_name..."
createdb -U "$db_user" "$db_name" 2>/dev/null || echo "Database may already exist"
echo "✓ Database ready"
echo ""

# Telegram bot setup
echo "Telegram Bot Setup"
echo "=================="
echo "1. Open Telegram and search for @BotFather"
echo "2. Send /newbot and follow the instructions"
echo "3. Copy the bot token"
echo "4. Add it to your .env file as TELEGRAM_BOT_TOKEN"
echo ""
read -p "Have you created your Telegram bot? (y/n): " telegram_done
if [ "$telegram_done" != "y" ]; then
    echo "⚠ Please create your Telegram bot before running the application"
fi
echo ""

# Test run
echo "Setup complete! 🎉"
echo ""
echo "Next steps:"
echo "1. Make sure your .env file has the correct values"
echo "2. Run the bot with: python3 main.py"
echo "3. Open Telegram and search for your bot"
echo "4. Send /start to begin!"
echo ""
read -p "Do you want to start the bot now? (y/n): " start_now
if [ "$start_now" = "y" ]; then
    python3 main.py
fi
