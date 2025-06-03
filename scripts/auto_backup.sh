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

# Function to clean old backups
cleanup_old_backups() {
    local environment=$1
    local backup_dir="./backups/${environment}"
    local days_to_keep=7  # Keep backups for 7 days

    print_message "Cleaning up backups older than ${days_to_keep} days..." "${YELLOW}"

    # Find and remove old backups
    find "$backup_dir" -type f -name "postgres_*.dump" -mtime +$days_to_keep -delete
    find "$backup_dir" -type f -name "redis_*.rdb" -mtime +$days_to_keep -delete
    find "$backup_dir" -type f -name "media_*.tar.gz" -mtime +$days_to_keep -delete

    print_message "Cleanup completed!" "${GREEN}"
}

# Main script
main() {
    local environment=$1

    if [ -z "$environment" ]; then
        print_message "Please specify the environment (local or production)" "${RED}"
        echo "Usage: ./auto_backup.sh [local|production]"
        exit 1
    fi

    if [ "$environment" != "local" ] && [ "$environment" != "production" ]; then
        print_message "Invalid environment. Use 'local' or 'production'" "${RED}"
        exit 1
    fi

    # Get the directory where the script is located
    SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

    # Change to the project root directory
    cd "$SCRIPT_DIR/.." || exit 1

    print_message "Starting automatic backup for ${environment} environment..." "${YELLOW}"

    # Run the backup script
    if ./scripts/backup.sh "$environment"; then
        print_message "Backup completed successfully!" "${GREEN}"

        # Clean up old backups
        cleanup_old_backups "$environment"
    else
        print_message "Error during backup!" "${RED}"
        exit 1
    fi
}

# Execute main function with all arguments
main "$@"
