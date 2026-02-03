#!/bin/bash
# Cron job para backup automático
# Adicione ao crontab: crontab -e
# 0 2 * * * /path/to/vms-v2/scripts/cron_backup.sh >> /var/log/vms_backup.log 2>&1

cd /path/to/vms-v2
./scripts/backup.sh

# Verifica se backup foi bem sucedido
if [ $? -eq 0 ]; then
    echo "$(date): Backup concluído com sucesso"
else
    echo "$(date): Erro no backup" >&2
    # Envia notificação (opcional)
    # curl -X POST https://hooks.slack.com/... -d '{"text":"Backup falhou!"}'
fi
