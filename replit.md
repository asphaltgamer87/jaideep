# Multi-AI Assistant Platform

## Overview

A Flask-based web application that provides users access to multiple AI services (ChatGPT, DeepSeek, OpenRouter) through a unified chat interface. The platform implements user authentication, usage tracking, and a freemium model where free users get 5 daily AI requests and premium users get unlimited access. Features a modern dark UI inspired by Bolt.new and supports various AI capabilities including text generation, image/video generation, and coding assistance.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

**Web Framework**: Flask application with SQLAlchemy ORM for database operations. Uses a modular structure separating routes, models, AI services, and configuration.

**Database Design**: SQLite database with User and UsageRecord models. User model handles authentication with password hashing and tracks premium status. UsageRecord tracks daily usage counts per user to enforce free tier limits.

**Authentication System**: Session-based authentication using Flask sessions. Users register with name, email, and phone, with password hashing via Werkzeug security utilities. Session state tracks user ID, name, and premium status.

**AI Service Integration**: Abstracted AIService class handles multiple AI providers:
- OpenAI GPT-5 for general chat and coding
- DeepSeek for image/video generation  
- OpenRouter for additional AI model access
Each service configured via environment variables for API keys.

**Usage Tracking**: Daily usage counters reset automatically and track per-user request counts. Free users limited to 5 requests daily, premium users unlimited. Usage incremented on each AI request.

**Frontend Architecture**: Server-side rendered Jinja2 templates with Bootstrap 5 for responsive design. Dark theme with gradient backgrounds and glassmorphism effects. JavaScript handles real-time chat interactions and form submissions.

**Session Management**: Flask sessions store user authentication state with secure session keys. ProxyFix middleware handles proxy headers for deployment compatibility.

## External Dependencies

**AI Services**:
- OpenAI API (GPT-5 model)
- DeepSeek API for media generation
- OpenRouter API for model variety

**Frontend Libraries**:
- Bootstrap 5.3.0 via CDN
- Font Awesome 6.4.0 for icons

**Python Packages**:
- Flask web framework
- SQLAlchemy ORM with Flask-SQLAlchemy
- OpenAI Python client
- Werkzeug for security utilities
- Requests for HTTP calls

**Database**: SQLite for user data and usage tracking (configured to support PostgreSQL via DATABASE_URL environment variable)

**Environment Configuration**: API keys and database URLs managed via environment variables for secure deployment across platforms.