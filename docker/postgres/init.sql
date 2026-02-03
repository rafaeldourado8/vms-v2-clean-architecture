-- Cria user e database
CREATE USER vms_user WITH PASSWORD 'vms_password';
CREATE DATABASE vms_hub;
GRANT ALL PRIVILEGES ON DATABASE vms_hub TO vms_user;

-- Conecta ao database e da permissoes
\c vms_hub
GRANT ALL ON SCHEMA public TO vms_user;
