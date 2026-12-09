# VoxDesk - Initial System Architecture

## Project
VoxDesk - AI-Powered Virtual Receptionist & Intelligent Customer Support System

## Frontend
- Angular
- TypeScript
- SCSS
- Angular Router
- Angular HttpClient

Location: voxdesk-frontend/

## Backend
- Java 25
- Spring Boot
- Spring Web
- Spring Security
- Spring Data JPA
- Bean Validation
- PostgreSQL JDBC Driver

Location: voxdesk-backend/

## Database
- PostgreSQL
- Relational data storage
- Spring Data JPA / Hibernate

## Telephony
- Asterisk PBX
- PJSIP
- Zoiper softphone for internal testing

## Initial Communication Flow
Angular Frontend
       |
       | HTTP / REST API
       v
Spring Boot Backend
       |
       | JPA / JDBC
       v
PostgreSQL Database

Telephony integration is a separate infrastructure component
and will be integrated and tested in the relevant development tasks.

## Security Direction
- Password hashing
- JWT authentication
- Role-based authorization
- Protected backend endpoints
- Protected frontend routes

## Important Scope Boundary
This document describes the initial architecture.
It does not claim that AI voice processing, public telephone
number integration, or production telephony is implemented.
