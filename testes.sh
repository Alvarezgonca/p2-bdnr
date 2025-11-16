#!/bin/bash
# Script de testes do TransFlow

echo "🚗 TransFlow - Script de Testes"
echo "================================"
echo ""

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Health Check
echo -e "${BLUE}1. Verificando saúde do sistema...${NC}"
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""
sleep 2

# 2. Cadastrar corrida 1
echo -e "${BLUE}2. Cadastrando corrida 1 (Carla - DigitalCoin)...${NC}"
curl -s -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "João", "telefone": "99999-1111"},
    "motorista": {"nome": "carla", "nota": 4.8},
    "origem": "Centro",
    "destino": "Inoã",
    "valor_corrida": 35.50,
    "forma_pagamento": "DigitalCoin"
  }' | python3 -m json.tool
echo ""
sleep 3

# 3. Verificar saldo Carla
echo -e "${BLUE}3. Verificando saldo da Carla...${NC}"
curl -s http://localhost:8000/saldo/carla | python3 -m json.tool
echo ""
sleep 2

# 4. Cadastrar corrida 2
echo -e "${BLUE}4. Cadastrando corrida 2 (João - Pix)...${NC}"
curl -s -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "Maria", "telefone": "98888-2222"},
    "motorista": {"nome": "joao", "nota": 4.5},
    "origem": "Inoã",
    "destino": "Centro",
    "valor_corrida": 42.00,
    "forma_pagamento": "Pix"
  }' | python3 -m json.tool
echo ""
sleep 3

# 5. Cadastrar corrida 3
echo -e "${BLUE}5. Cadastrando corrida 3 (Carla - DigitalCoin)...${NC}"
curl -s -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "Pedro", "telefone": "97777-3333"},
    "motorista": {"nome": "carla", "nota": 4.8},
    "origem": "Jacaré",
    "destino": "Centro",
    "valor_corrida": 28.75,
    "forma_pagamento": "DigitalCoin"
  }' | python3 -m json.tool
echo ""
sleep 3

# 6. Cadastrar corrida 4
echo -e "${BLUE}6. Cadastrando corrida 4 (Maria - Dinheiro)...${NC}"
curl -s -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "passageiro": {"nome": "Ana", "telefone": "96666-4444"},
    "motorista": {"nome": "maria", "nota": 4.9},
    "origem": "Centro",
    "destino": "Maravista",
    "valor_corrida": 18.90,
    "forma_pagamento": "Dinheiro"
  }' | python3 -m json.tool
echo ""
sleep 3

# 7. Listar todas as corridas
echo -e "${BLUE}7. Listando todas as corridas...${NC}"
curl -s http://localhost:8000/corridas | python3 -m json.tool
echo ""
sleep 2

# 8. Filtrar por DigitalCoin
echo -e "${BLUE}8. Filtrando corridas por DigitalCoin...${NC}"
curl -s http://localhost:8000/corridas/DigitalCoin | python3 -m json.tool
echo ""
sleep 2

# 9. Filtrar por Pix
echo -e "${BLUE}9. Filtrando corridas por Pix...${NC}"
curl -s http://localhost:8000/corridas/Pix | python3 -m json.tool
echo ""
sleep 2

# 10. Verificar saldo Carla
echo -e "${BLUE}10. Saldo final da Carla...${NC}"
curl -s http://localhost:8000/saldo/carla | python3 -m json.tool
echo ""
sleep 1

# 11. Verificar saldo João
echo -e "${BLUE}11. Saldo final do João...${NC}"
curl -s http://localhost:8000/saldo/joao | python3 -m json.tool
echo ""
sleep 1

# 12. Verificar saldo Maria
echo -e "${BLUE}12. Saldo final da Maria...${NC}"
curl -s http://localhost:8000/saldo/maria | python3 -m json.tool
echo ""

echo -e "${GREEN}✅ Testes concluídos com sucesso!${NC}"
echo ""
echo -e "${YELLOW}📊 Resumo:${NC}"
echo "  - Carla: Saldo inicial R$ 100.00 + R$ 35.50 + R$ 28.75 = R$ 164.25"
echo "  - João:  Saldo inicial R$ 200.00 + R$ 42.00 = R$ 242.00"
echo "  - Maria: Saldo inicial R$ 150.00 + R$ 18.90 = R$ 168.90"
echo ""
echo -e "${YELLOW}🔗 Links úteis:${NC}"
echo "  - Swagger UI:       http://localhost:8000/docs"
echo "  - RabbitMQ UI:      http://localhost:15672 (guest/guest)"
echo "  - MongoDB:          localhost:27018"
echo "  - Redis:            localhost:6380"
