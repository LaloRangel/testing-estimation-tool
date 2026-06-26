# 📦 Guía de Instalación de Node.js en macOS

## 🎯 Objetivo
Instalar Node.js LTS (Long Term Support) en tu Mac para poder ejecutar el proyecto frontend de Vue.js.

---

## ✅ Método 1: Instalación con Homebrew (RECOMENDADO)

Homebrew es el gestor de paquetes más popular para macOS y facilita la instalación y actualización de Node.js.

### Paso 1: Verificar si Homebrew está instalado

Abre la Terminal y ejecuta:
```bash
brew --version
```

**Si ves una versión (ej: Homebrew 4.x.x):** ✅ Homebrew está instalado, continúa al Paso 2.

**Si ves "command not found":** ⚠️ Necesitas instalar Homebrew primero.

### Paso 1.1: Instalar Homebrew (si no lo tienes)

Ejecuta este comando en la Terminal:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

- Presiona ENTER cuando te lo pida
- Ingresa tu contraseña de Mac cuando te la solicite
- Espera a que termine la instalación (puede tomar 5-10 minutos)

Después de la instalación, sigue las instrucciones en pantalla para agregar Homebrew al PATH.

### Paso 2: Instalar Node.js con Homebrew

```bash
# Actualizar Homebrew
brew update

# Instalar Node.js LTS
brew install node@20

# Vincular Node.js
brew link node@20
```

### Paso 3: Verificar la instalación

```bash
node --version
# Deberías ver algo como: v20.x.x

npm --version
# Deberías ver algo como: 10.x.x
```

✅ **¡Listo!** Node.js está instalado correctamente.

---

## 🔄 Método 2: Instalación Directa desde nodejs.org

Si prefieres no usar Homebrew, puedes instalar Node.js directamente.

### Paso 1: Descargar Node.js

1. Abre tu navegador web
2. Ve a: **https://nodejs.org/**
3. Descarga la versión **LTS** (Long Term Support)
   - Busca el botón verde que dice "20.x.x LTS (Recommended For Most Users)"
   - Haz clic para descargar el archivo `.pkg`

### Paso 2: Instalar el paquete

1. Abre el archivo `.pkg` descargado
2. Sigue el asistente de instalación:
   - Haz clic en "Continuar"
   - Acepta los términos de licencia
   - Selecciona el disco de instalación
   - Haz clic en "Instalar"
   - Ingresa tu contraseña de Mac
   - Espera a que termine la instalación

### Paso 3: Verificar la instalación

Abre una **nueva** Terminal y ejecuta:
```bash
node --version
npm --version
```

✅ **¡Listo!** Node.js está instalado correctamente.

---

## 🚀 Después de Instalar Node.js

### 1. Navegar al directorio del proyecto

```bash
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG/frontend
```

### 2. Instalar las dependencias del proyecto

```bash
npm install
```

Este comando:
- Lee el archivo `package.json`
- Descarga todas las dependencias necesarias
- Crea la carpeta `node_modules`
- Puede tomar 2-5 minutos

### 3. Iniciar el servidor de desarrollo

```bash
npm run dev
```

Deberías ver algo como:
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
➜  press h to show help
```

### 4. Abrir la aplicación en el navegador

Abre tu navegador y ve a: **http://localhost:5173/**

---

## 🔧 Comandos Útiles

### Verificar versiones instaladas
```bash
node --version
npm --version
```

### Actualizar npm (si es necesario)
```bash
npm install -g npm@latest
```

### Ver paquetes instalados globalmente
```bash
npm list -g --depth=0
```

### Limpiar caché de npm (si hay problemas)
```bash
npm cache clean --force
```

---

## ❓ Solución de Problemas

### Problema: "command not found: node"

**Solución:**
1. Cierra y vuelve a abrir la Terminal
2. Si persiste, verifica que Node.js se instaló correctamente
3. Intenta reinstalar Node.js

### Problema: "permission denied" al instalar paquetes

**Solución:**
```bash
# NO uses sudo con npm
# En su lugar, configura npm para usar un directorio sin permisos especiales
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.zshrc
source ~/.zshrc
```

### Problema: Errores al ejecutar "npm install"

**Solución:**
```bash
# Eliminar node_modules y package-lock.json
rm -rf node_modules package-lock.json

# Limpiar caché
npm cache clean --force

# Reinstalar
npm install
```

### Problema: Puerto 5173 ya está en uso

**Solución:**
```bash
# Matar el proceso que usa el puerto
lsof -ti:5173 | xargs kill -9

# O usar otro puerto
npm run dev -- --port 3000
```

---

## 📚 Recursos Adicionales

- **Documentación oficial de Node.js:** https://nodejs.org/docs/
- **Documentación de npm:** https://docs.npmjs.com/
- **Homebrew:** https://brew.sh/
- **Vite (nuestro build tool):** https://vitejs.dev/

---

## ✅ Checklist de Instalación

- [ ] Homebrew instalado (o descarga directa completada)
- [ ] Node.js instalado
- [ ] npm instalado
- [ ] Versiones verificadas con `node --version` y `npm --version`
- [ ] Navegado al directorio `frontend/`
- [ ] Ejecutado `npm install` exitosamente
- [ ] Servidor de desarrollo iniciado con `npm run dev`
- [ ] Aplicación abierta en http://localhost:5173/

---

## 🎉 ¡Listo para Desarrollar!

Una vez completados todos los pasos, estarás listo para:
- Desarrollar componentes Vue.js
- Probar la aplicación en tiempo real
- Integrar con el backend FastAPI
- Construir la aplicación para producción

---

**Siguiente paso:** Una vez instalado Node.js, ejecuta `npm install` en el directorio `frontend/` y luego `npm run dev` para iniciar el servidor de desarrollo.

*Creado para el proyecto Testing Estimation Tool - Phase 5*