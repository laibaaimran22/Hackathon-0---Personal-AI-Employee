# Odoo 19 Community Setup

This directory contains the Docker Compose configuration for running Odoo 19 Community Edition with PostgreSQL 15.

## Quick Start

### 1. Start Odoo and PostgreSQL
```bash
cd Gold_Tier/odoo
docker-compose up -d
```

### 2. Access Odoo
Open your browser and navigate to: http://localhost:8069

### 3. Create Database
- Click "Create Database"
- Master password: `odoo`
- Database name: `ai_employee`
- Email: your email
- Password: your password
- Language: English (US)
- Country: Your country
- Click "Create Database"

## Services

### Odoo Web (port 8069)
- Image: odoo:19
- Access: http://localhost:8069
- Default admin password: admin

### PostgreSQL Database (port 5432 - internal only)
- Image: postgres:15
- Database: odoo
- User: odoo
- Password: odoo

## Docker Compose Commands

### Start services
```bash
docker-compose up -d
```

### Stop services
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f
```

### Restart services
```bash
docker-compose restart
```

### Rebuild containers
```bash
docker-compose up -d --build
```

## Volumes

- `db-data`: PostgreSQL database data
- `odoo-web-data`: Odoo configuration and addons

## Network

- `odoo-network`: Bridge network for internal communication

## Integration with AI Employee

Once Odoo is set up, you can integrate it with your AI Employee system using:
- XML-RPC API for reading/writing Odoo data
- Odoo webhooks for real-time updates
- Custom Odoo modules for AI-driven automation

## Troubleshooting

### Port 8069 already in use
Change the port in docker-compose.yml:
```yaml
ports:
  - "8070:8069"  # Use 8070 instead
```

### Database connection errors
Check if PostgreSQL is running:
```bash
docker-compose ps
```

### Reset everything
```bash
docker-compose down -v  # Removes all data
docker-compose up -d
```

## Next Steps

1. Install required Odoo modules for your business
2. Configure Odoo XML-RPC credentials in .env file
3. Create Odoo integration scripts in Gold_Tier/
4. Set up automated workflows between Odoo and AI Employee