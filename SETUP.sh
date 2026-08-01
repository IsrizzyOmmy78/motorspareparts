#!/bin/bash
# Quick Setup Guide for Motor Spare Parts Trading System

echo "=== Motor Spare Parts Trading System - Setup Guide ==="
echo ""

# Activate virtual environment (for Linux/Mac)
echo "1. Activating Python virtual environment..."
source .venv/bin/activate  # For Linux/Mac
# For Windows, use: .venv\Scripts\activate

echo ""
echo "2. Running Django migrations (if not done)..."
python manage.py migrate

echo ""
echo "3. Creating admin user..."
echo "   Run: python manage.py create_admin <username> <email>"
echo "   Example: python manage.py create_admin admin admin@motorparts.com"

echo ""
echo "4. Starting development server..."
python manage.py runserver

echo ""
echo "=== Access the Application ==="
echo "Home Page:         http://127.0.0.1:8000/"
echo "Buyer/Seller Login: http://127.0.0.1:8000/users/login/"
echo "Admin Login:       http://127.0.0.1:8000/users/admin/login/"
echo "Seller Register:   http://127.0.0.1:8000/seller/register/"
echo "General Register:  http://127.0.0.1:8000/users/register/"
echo ""
echo "Django Admin:      http://127.0.0.1:8000/admin/"
echo ""
