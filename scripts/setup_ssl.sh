#!/bin/bash
set -e

echo "🔒 VMS System Hub - SSL Setup (Let's Encrypt)"
echo "=============================================="

# Variáveis
DOMAIN=$1
EMAIL=$2

if [ -z "$DOMAIN" ] || [ -z "$EMAIL" ]; then
    echo "Uso: ./setup_ssl.sh <domain> <email>"
    echo "Exemplo: ./setup_ssl.sh vms.example.com admin@example.com"
    exit 1
fi

echo "📋 Configuração:"
echo "  Domínio: $DOMAIN"
echo "  Email: $EMAIL"

# Cria diretórios
mkdir -p certbot/conf
mkdir -p certbot/www

echo "🌐 Obtendo certificado SSL..."
docker-compose -f docker-compose.prod.yml run --rm certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN

echo "✅ Certificado obtido!"

# Atualiza nginx.conf para HTTPS
cat > docker/nginx/nginx.conf << EOF
upstream api {
    server api:8000;
}

server {
    listen 80;
    server_name $DOMAIN;
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://\$host\$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name $DOMAIN;
    client_max_body_size 100M;

    ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    add_header Strict-Transport-Security "max-age=31536000" always;

    location / {
        proxy_pass http://api;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /stream/ {
        proxy_pass http://api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 86400;
    }
}
EOF

echo "🔄 Reiniciando Nginx..."
docker-compose -f docker-compose.prod.yml restart nginx

echo "✅ HTTPS configurado com sucesso!"
echo "🔗 Acesse: https://$DOMAIN"
