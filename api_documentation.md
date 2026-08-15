# EduCore API Documentation

## Overview

EduCore provides a comprehensive REST API for school management. All endpoints require authentication using JWT tokens.

**Base URL:** `https://api.educore.com/v1/`

**Authentication:** Bearer Token

## Authentication

### Login
```http
POST /api/token/
Content-Type: application/json

{
    "username": "admin",
    "password": "password123"
}