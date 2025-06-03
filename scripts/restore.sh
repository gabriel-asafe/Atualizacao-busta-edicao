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

# Function to validate backup file
validate_backup_file() {
    local backup_file=$1
    local backup_type=$2

    if [ ! -f "$backup_file" ]; then
        print_message "Backup file not found: $backup_file" "${RED}"
        exit 1
    fi

    # Check if the file is in the correct directory structure
    if [[ "$backup_file" != *"/backups/"* ]]; then
        print_message "Backup file should be in the backups directory" "${RED}"
        exit 1
    fi

    # Validate file extension based on backup type
    if [ "$backup_type" = "postgres" ] && [[ "$backup_file" != *.dump ]]; then
        print_message "PostgreSQL backup file should have .dump extension" "${RED}"
        exit 1
    elif [ "$backup_type" = "redis" ] && [[ "$backup_file" != *.rdb ]]; then
        print_message "Redis backup file should have .rdb extension" "${RED}"
        exit 1
    elif [ "$backup_type" = "media" ] && [[ "$backup_file" != *.tar.gz ]]; then
        print_message "Media backup file should have .tar.gz extension" "${RED}"
        exit 1
    fi
}

# Function to restore PostgreSQL data
restore_postgres() {
    local environment=$1
    local backup_file=$2
    local container_name="suapre_${environment}_postgres"

    # Validate backup file
    validate_backup_file "$backup_file" "postgres"

    # Get PostgreSQL credentials
    get_postgres_credentials "$environment"

    print_message "Starting PostgreSQL restore for ${environment} environment..." "${YELLOW}"

    # Terminate all existing connections to the database
    print_message "Terminating existing connections..." "${YELLOW}"
    if ! docker exec "$container_name" psql -U "$POSTGRES_USER" -c "
        SELECT pg_terminate_backend(pg_stat_activity.pid)
        FROM pg_stat_activity
        WHERE pg_stat_activity.datname = '$POSTGRES_DB'
        AND pid <> pg_backend_pid();" postgres; then
        print_message "Error terminating connections!" "${RED}"
        exit 1
    fi

    # Drop and recreate the database
    print_message "Dropping and recreating database..." "${YELLOW}"
    if ! docker exec "$container_name" psql -U "$POSTGRES_USER" -c "DROP DATABASE IF EXISTS $POSTGRES_DB;" postgres; then
        print_message "Error dropping database!" "${RED}"
        exit 1
    fi

    if ! docker exec "$container_name" psql -U "$POSTGRES_USER" -c "CREATE DATABASE $POSTGRES_DB;" postgres; then
        print_message "Error creating database!" "${RED}"
        exit 1
    fi

    # Restore the backup
    print_message "Restoring database from backup..." "${YELLOW}"
    if docker exec -i "$container_name" pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" < "$backup_file"; then
        print_message "PostgreSQL restore completed successfully!" "${GREEN}"
    else
        print_message "Error during PostgreSQL restore!" "${RED}"
        exit 1
    fi
}

# Function to restore Redis data
restore_redis() {
    local environment=$1
    local backup_file=$2
    local container_name="suapre_${environment}_redis"

    # Validate backup file
    validate_backup_file "$backup_file" "redis"

    print_message "Starting Redis restore for ${environment} environment..." "${YELLOW}"

    # Stop Redis to ensure no data is being written
    print_message "Stopping Redis..." "${YELLOW}"
    if ! docker stop "$container_name"; then
        print_message "Error stopping Redis container!" "${RED}"
        exit 1
    fi

    # Copy the backup file to the container
    print_message "Copying backup file to Redis container..." "${YELLOW}"
    if ! docker cp "$backup_file" "${container_name}:/data/dump.rdb"; then
        print_message "Error copying backup file to Redis container!" "${RED}"
        docker start "$container_name"
        exit 1
    fi

    # Start Redis
    print_message "Starting Redis..." "${YELLOW}"
    if ! docker start "$container_name"; then
        print_message "Error starting Redis container!" "${RED}"
        exit 1
    fi

    print_message "Redis restore completed successfully!" "${GREEN}"
}

# Function to restore media files
restore_media() {
    local environment=$1
    local backup_file=$2
    local django_container="suapre_${environment}_django"

    # Validate backup file
    validate_backup_file "$backup_file" "media"

    print_message "Starting media files restore for ${environment} environment..." "${YELLOW}"

    # Create a temporary directory for extraction
    local temp_dir=$(mktemp -d)

    # Extract the backup to the temporary directory
    print_message "Extracting backup to temporary directory..." "${YELLOW}"
    if ! tar xzf "$backup_file" -C "$temp_dir"; then
        print_message "Error extracting backup file!" "${RED}"
        rm -rf "$temp_dir"
        exit 1
    fi

    # Copy the extracted files to the Django container
    print_message "Copying files to Django container..." "${YELLOW}"
    if ! docker cp "$temp_dir/." "${django_container}:/app/suapre/media/"; then
        print_message "Error copying files to Django container!" "${RED}"
        rm -rf "$temp_dir"
        exit 1
    fi

    # Clean up temporary directory
    rm -rf "$temp_dir"

    print_message "Media files restore completed successfully!" "${GREEN}"
}

# Function to list available backups
list_backups() {
    local environment=$1
    local backup_dir="./backups/${environment}"

    if [ ! -d "$backup_dir" ]; then
        print_message "No backups found for ${environment} environment" "${RED}"
        exit 1
    fi

    print_message "Available backups for ${environment} environment:" "${YELLOW}"
    echo "PostgreSQL backups:"
    ls -1 "$backup_dir"/postgres_*.dump 2>/dev/null || echo "No PostgreSQL backups found"
    echo -e "\nRedis backups:"
    ls -1 "$backup_dir"/redis_*.rdb 2>/dev/null || echo "No Redis backups found"
    echo -e "\nMedia backups:"
    ls -1 "$backup_dir"/media_*.tar.gz 2>/dev/null || echo "No media backups found"
}

# Main script
main() {
    local environment=$1
    local action=$2
    local backup_file=$3

    if [ -z "$environment" ] || [ -z "$action" ]; then
        print_message "Please specify the environment and action" "${RED}"
        echo "Usage:"
        echo "  List backups: ./restore.sh [local|production] list"
        echo "  Restore PostgreSQL: ./restore.sh [local|production] postgres [backup_file]"
        echo "  Restore Redis: ./restore.sh [local|production] redis [backup_file]"
        echo "  Restore Media: ./restore.sh [local|production] media [backup_file]"
        exit 1
    fi

    if [ "$environment" != "local" ] && [ "$environment" != "production" ]; then
        print_message "Invalid environment. Use 'local' or 'production'" "${RED}"
        exit 1
    fi

    case "$action" in
        "list")
            list_backups "$environment"
            ;;
        "postgres")
            if [ -z "$backup_file" ]; then
                print_message "Please specify the backup file" "${RED}"
                echo "Usage: ./restore.sh [local|production] postgres [backup_file]"
                exit 1
            fi
            restore_postgres "$environment" "$backup_file"
            ;;
        "redis")
            if [ -z "$backup_file" ]; then
                print_message "Please specify the backup file" "${RED}"
                echo "Usage: ./restore.sh [local|production] redis [backup_file]"
                exit 1
            fi
            restore_redis "$environment" "$backup_file"
            ;;
        "media")
            if [ -z "$backup_file" ]; then
                print_message "Please specify the backup file" "${RED}"
                echo "Usage: ./restore.sh [local|production] media [backup_file]"
                exit 1
            fi
            restore_media "$environment" "$backup_file"
            ;;
        *)
            print_message "Invalid action. Use 'list', 'postgres', 'redis', or 'media'" "${RED}"
            exit 1
            ;;
    esac
}

# Execute main function with all arguments
main "$@"
