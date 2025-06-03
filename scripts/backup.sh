#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_message() {
    echo -e "${2}${1}${NC}"
}

# Function to get PostgreSQL credentials from env file
get_postgres_credentials() {
    local environment=$1
    local env_file="./.envs/.${environment}/.postgres"

    if [ ! -f "$env_file" ]; then
        print_message "PostgreSQL environment file not found: $env_file" "${RED}"
        exit 1
    fi

    # Source the environment file
    source "$env_file"

    # Export the credentials
    export POSTGRES_USER
    export POSTGRES_PASSWORD
    export POSTGRES_DB
}

# Function to backup PostgreSQL data
backup_postgres() {
    local environment=$1
    local container_name="suapre_${environment}_postgres"
    local backup_dir="./backups/${environment}"
    local timestamp=$(date +%Y%m%d_%H%M%S)

    # Get PostgreSQL credentials
    get_postgres_credentials "$environment"

    # Create backup directory if it doesn't exist
    mkdir -p "$backup_dir"

    print_message "Starting PostgreSQL backup for ${environment} environment..." "${YELLOW}"

    # Execute pg_dump inside the container
    if docker exec "$container_name" pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -F c > "${backup_dir}/postgres_${timestamp}.dump"; then
        print_message "PostgreSQL backup completed successfully!" "${GREEN}"
    else
        print_message "Error during PostgreSQL backup!" "${RED}"
        exit 1
    fi
}

# Function to backup Redis data
backup_redis() {
    local environment=$1
    local container_name="suapre_${environment}_redis"
    local backup_dir="./backups/${environment}"
    local timestamp=$(date +%Y%m%d_%H%M%S)

    # Create backup directory if it doesn't exist
    mkdir -p "$backup_dir"

    print_message "Starting Redis backup for ${environment} environment..." "${YELLOW}"

    # Save Redis data
    if docker exec "$container_name" redis-cli SAVE; then
        # Copy the dump.rdb file from the container
        if docker cp "${container_name}:/data/dump.rdb" "${backup_dir}/redis_${timestamp}.rdb"; then
            print_message "Redis backup completed successfully!" "${GREEN}"
        else
            print_message "Error copying Redis dump file!" "${RED}"
            exit 1
        fi
    else
        print_message "Error during Redis backup!" "${RED}"
        exit 1
    fi
}

# Function to backup media files
backup_media() {
    local environment=$1
    local backup_dir="./backups/${environment}"
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local django_container="suapre_${environment}_django"

    # Create backup directory if it doesn't exist
    mkdir -p "$backup_dir"

    print_message "Starting media files backup for ${environment} environment..." "${YELLOW}"

    # Create backup using tar inside the Django container
    if docker exec "$django_container" tar czf - -C /app/suapre/media . > "${backup_dir}/media_${timestamp}.tar.gz"; then
        print_message "Media files backup completed successfully!" "${GREEN}"
    else
        print_message "Error during media files backup!" "${RED}"
        exit 1
    fi
}

# Main script
main() {
    local environment=$1

    if [ -z "$environment" ]; then
        print_message "Please specify the environment (local or production)" "${RED}"
        echo "Usage: ./backup.sh [local|production]"
        exit 1
    fi

    if [ "$environment" != "local" ] && [ "$environment" != "production" ]; then
        print_message "Invalid environment. Use 'local' or 'production'" "${RED}"
        exit 1
    fi

    print_message "Starting backup process for ${environment} environment..." "${YELLOW}"

    # Backup PostgreSQL
    backup_postgres "$environment"

    # Backup Redis
    backup_redis "$environment"

    # Backup media files
    backup_media "$environment"

    print_message "Backup process completed for ${environment} environment!" "${GREEN}"
}

# Execute main function with all arguments
main "$@"
