#!/bin/bash
# Script to add enrichment columns to existing database

echo "Adding enrichment columns to certificates table..."

docker exec -it certhunt-backend python init_db.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Migration completed successfully!"
    echo ""
    echo "Verifying columns..."
    docker exec -it certhunt-db psql -U postgres -d certhunt -c "\d certificates" | grep -E "ip_address|reverse_dns|enrichment"
    echo ""
    echo "Restarting backend to clear transaction errors..."
    docker compose restart backend
    echo ""
    echo "✅ Done! Check logs with: docker compose logs backend -f"
else
    echo "❌ Migration failed. Check the error above."
    exit 1
fi
