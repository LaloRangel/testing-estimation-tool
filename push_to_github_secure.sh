#!/bin/bash

# Script para subir código a GitHub
# Testing Estimation Tool

echo "🚀 Iniciando proceso de subida a GitHub..."
echo ""

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Variables
REPO_URL="https://github.com/LaloRangel/testing-estimation-tool.git"
GITHUB_USER="LaloRangel"
GITHUB_TOKEN="$1"  # Token pasado como argumento

# Verificar que se proporcionó el token
if [ -z "$GITHUB_TOKEN" ]; then
    echo -e "${RED}❌ Error: Debes proporcionar el token como argumento${NC}"
    echo "Uso: ./push_to_github_secure.sh YOUR_TOKEN"
    exit 1
fi

# Navegar al directorio del proyecto
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG

echo -e "${BLUE}📁 Directorio actual: $(pwd)${NC}"
echo ""

# Paso 1: Inicializar repositorio Git
echo -e "${BLUE}1️⃣  Inicializando repositorio Git...${NC}"
if [ -d ".git" ]; then
    echo -e "${GREEN}✅ Repositorio Git ya existe${NC}"
else
    git init
    echo -e "${GREEN}✅ Repositorio Git inicializado${NC}"
fi
echo ""

# Paso 2: Configurar usuario Git
echo -e "${BLUE}2️⃣  Configurando usuario Git...${NC}"
git config user.name "LaloRangel"
git config user.email "lalo.rangel@example.com"
echo -e "${GREEN}✅ Usuario configurado${NC}"
echo ""

# Paso 3: Agregar todos los archivos
echo -e "${BLUE}3️⃣  Agregando archivos al staging...${NC}"
git add .
echo -e "${GREEN}✅ Archivos agregados${NC}"
echo ""

# Paso 4: Crear commit inicial
echo -e "${BLUE}4️⃣  Creando commit inicial...${NC}"
git commit -m "Initial commit: Testing Estimation Tool

Complete backend implementation with:
- FastAPI REST API with 40+ endpoints
- PostgreSQL database with 11 models
- JWT authentication & RBAC authorization
- Comprehensive test suite (80+ tests, 95%+ coverage)
- Seed data script with sample data
- CI/CD pipeline with GitHub Actions
- Complete documentation and setup guides

Phases completed:
- Phase 1: Foundation (models, security, structure)
- Phase 2: Core Features (schemas, API endpoints)
- Phase 3: Testing & Refinement (tests, seed data, docs)

Tech Stack: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL, Pytest"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Commit creado exitosamente${NC}"
else
    echo -e "${RED}❌ Error al crear commit${NC}"
    exit 1
fi
echo ""

# Paso 5: Configurar remote con token
echo -e "${BLUE}5️⃣  Configurando repositorio remoto...${NC}"
REMOTE_URL="https://${GITHUB_USER}:${GITHUB_TOKEN}@github.com/LaloRangel/testing-estimation-tool.git"

# Eliminar remote si existe
git remote remove origin 2>/dev/null

# Agregar nuevo remote
git remote add origin "$REMOTE_URL"
echo -e "${GREEN}✅ Repositorio remoto configurado${NC}"
echo ""

# Paso 6: Renombrar branch a main
echo -e "${BLUE}6️⃣  Renombrando branch a main...${NC}"
git branch -M main
echo -e "${GREEN}✅ Branch renombrado a main${NC}"
echo ""

# Paso 7: Push a GitHub
echo -e "${BLUE}7️⃣  Subiendo código a GitHub (main branch)...${NC}"
git push -u origin main

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Código subido exitosamente a main${NC}"
else
    echo -e "${RED}❌ Error al subir código${NC}"
    exit 1
fi
echo ""

# Paso 8: Crear y subir branch develop
echo -e "${BLUE}8️⃣  Creando branch develop...${NC}"
git checkout -b develop
echo -e "${GREEN}✅ Branch develop creado${NC}"
echo ""

echo -e "${BLUE}9️⃣  Subiendo branch develop a GitHub...${NC}"
git push -u origin develop

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Branch develop subido exitosamente${NC}"
else
    echo -e "${RED}❌ Error al subir branch develop${NC}"
    exit 1
fi
echo ""

# Regresar a main
git checkout main

# Limpiar credenciales del remote (seguridad)
echo -e "${BLUE}🔒 Limpiando credenciales del remote...${NC}"
git remote set-url origin "https://github.com/LaloRangel/testing-estimation-tool.git"
echo -e "${GREEN}✅ Credenciales limpiadas${NC}"
echo ""

# Resumen final
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🎉 ¡CÓDIGO SUBIDO EXITOSAMENTE A GITHUB!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${BLUE}📊 Resumen:${NC}"
echo -e "  ✅ Repositorio: https://github.com/LaloRangel/testing-estimation-tool"
echo -e "  ✅ Branch main: Subido"
echo -e "  ✅ Branch develop: Subido"
echo -e "  ✅ Archivos: $(git ls-files | wc -l | tr -d ' ') archivos"
echo ""
echo -e "${BLUE}🔗 Próximos pasos:${NC}"
echo -e "  1. Visita: https://github.com/LaloRangel/testing-estimation-tool"
echo -e "  2. Verifica que todos los archivos estén presentes"
echo -e "  3. Revisa el pipeline de CI/CD en la pestaña 'Actions'"
echo -e "  4. Configura branch protection rules (opcional)"
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Made with Bob
