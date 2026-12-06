#!/bin/bash
# SignalScout Backup Script for Linux/MacOS

set -e

# Create backup directory if it doesn't exist
mkdir -p backups

# Generate timestamp
TIMESTAMP=$(date +%Y%m%d-%H%M%S)

echo "SignalScout Backup - $TIMESTAMP"
echo "======================================"

# Backup database
if [ -f "data/app.db" ]; then
    echo "Backing up database..."
    cp data/app.db "backups/app.db.$TIMESTAMP"
    echo "  ✓ Database backed up: backups/app.db.$TIMESTAMP"
else
    echo "  ⚠ No database found to backup"
fi

# Backup .env file
if [ -f ".env" ]; then
    echo "Backing up configuration..."
    cp .env "backups/.env.$TIMESTAMP"
    echo "  ✓ Configuration backed up: backups/.env.$TIMESTAMP"
else
    echo "  ⚠ No .env file found"
fi

# Backup logs (if any)
if [ -d "logs" ] && [ "$(ls -A logs)" ]; then
    echo "Backing up logs..."
    mkdir -p "backups/logs"
    cp -r logs "backups/logs/$TIMESTAMP"
    echo "  ✓ Logs backed up: backups/logs/$TIMESTAMP"
fi

# Create full backup archive
echo "Creating full backup archive..."
tar -czf "backups/signalscout_full_$TIMESTAMP.tar.gz" data logs models .env 2>/dev/null || {
    echo "  ⚠ Failed to create full archive (some files may be missing)"
}
if [ -f "backups/signalscout_full_$TIMESTAMP.tar.gz" ]; then
    echo "  ✓ Full backup created: backups/signalscout_full_$TIMESTAMP.tar.gz"
fi

# PostgreSQL backup (if using docker-compose with postgres)
if docker-compose ps postgres &>/dev/null; then
    echo "Backing up PostgreSQL database..."
    docker-compose exec -T postgres pg_dump -U signalscout signalscout > "backups/postgres_$TIMESTAMP.sql"
    echo "  ✓ PostgreSQL backup created: backups/postgres_$TIMESTAMP.sql"
fi

# Clean old backups (keep last 30)
echo ""
echo "Cleaning old backups (keeping last 30)..."
cd backups
ls -t app.db.* 2>/dev/null | tail -n +31 | xargs -r rm
ls -t signalscout_full_*.tar.gz 2>/dev/null | tail -n +31 | xargs -r rm
ls -t postgres_*.sql 2>/dev/null | tail -n +31 | xargs -r rm
cd ..

echo ""
echo "======================================"
echo "Backup complete!"
echo "Location: $(pwd)/backups"
echo ""
echo "To restore:"
echo "  1. Stop the application: docker-compose down"
echo "  2. Copy desired backup to data/app.db"
echo "     or restore PostgreSQL: docker-compose exec -T postgres psql -U signalscout signalscout < backups/postgres_TIMESTAMP.sql"
echo "  3. Start the application: docker-compose up -d"
echo ""
