# Scripts de Backup e Restauração

Este diretório contém scripts para fazer backup e restaurar os dados da aplicação SUAPRE.

## Scripts Disponíveis

- `backup.sh`: Cria backups do banco de dados PostgreSQL, dados do Redis e arquivos de mídia
- `restore.sh`: Restaura dados de backups previamente criados

## Como Usar

### Backup

Para criar um backup de todos os dados (PostgreSQL, Redis e arquivos de mídia):

```bash
./scripts/backup.sh [local|production]
```

Isso criará arquivos de backup com timestamp no diretório `./backups/[ambiente]`:
- `postgres_YYYYMMDD_HHMMSS.dump`: Backup do banco de dados PostgreSQL
- `redis_YYYYMMDD_HHMMSS.rdb`: Backup dos dados do Redis
- `media_YYYYMMDD_HHMMSS.tar.gz`: Backup dos arquivos de mídia

### Restauração

Para listar os backups disponíveis:
```bash
./scripts/restore.sh [local|production] list
```

Para restaurar o banco de dados PostgreSQL:
```bash
./scripts/restore.sh [local|production] postgres [arquivo_backup]
```

Para restaurar os dados do Redis:
```bash
./scripts/restore.sh [local|production] redis [arquivo_backup]
```

Para restaurar os arquivos de mídia:
```bash
./scripts/restore.sh [local|production] media [arquivo_backup]
```

## Localização dos Backups

Os backups são armazenados no diretório `./backups/[ambiente]`, onde `[ambiente]` pode ser `local` ou `production`.

## Observações Importantes

1. Sempre pare a aplicação antes de restaurar dados
2. Certifique-se de ter espaço suficiente em disco para os backups
3. O processo de restauração irá sobrescrever os dados existentes
4. Para o PostgreSQL, o banco de dados será excluído e recriado durante a restauração
5. Para o Redis, o container será parado durante a restauração
6. Para os arquivos de mídia, os arquivos existentes serão substituídos pelo conteúdo do backup

## Requisitos

- Docker e Docker Compose devem estar instalados e em execução
- Espaço suficiente em disco para os backups
- Permissões adequadas para executar os scripts
