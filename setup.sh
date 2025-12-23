#!/usr/bin/env bash

ROOT_DIR=$(pwd)
ELECTRON_DIR="$ROOT_DIR/electron"

check_docker_engine() {
    if ! docker info &> /dev/null; then
        echo "🛠️ Docker Engine no está corriendo. Intentando iniciarlo..."

        # Detectar sistema operativo
        case "$OSTYPE" in
            msys*|cygwin*|win32*)
                echo "🔍 Detectado Windows..."
                powershell.exe -Command "Start-Process 'C:\Program Files\Docker\Docker\Docker Desktop.exe'"
                echo "⌛ Esperando a que Docker Desktop arranque..."
                sleep 10
                ;;
            linux*)
                echo "🔍 Detectado Linux..."
                if systemctl is-active --quiet docker; then
                    echo "✅ Docker ya está corriendo."
                else
                    echo "🔧 Iniciando el servicio Docker con systemctl..."
                    sudo systemctl start docker || {
                        echo "❌ No se pudo iniciar Docker. Iniciá Docker manualmente."
                        sleep 5
                        exit 1
                    }
                    sleep 5
                fi
                ;;
            *)
                echo "❌ Sistema operativo no soportado automáticamente. Iniciá Docker manualmente."
                sleep 5
                exit 1
                ;;
        esac

        # Verificar nuevamente si Docker está corriendo
        if ! docker info &> /dev/null; then
            echo "❌ Docker no pudo arrancar, probablemente no se encuentra disponible para el usuario actual."
            echo "🔐 Es probable que tu usuario no tenga permisos para usar Docker sin sudo."
            echo "💡 Solución: ejecutá 'sudo usermod -aG docker \$USER' y cerrá sesión."
            sleep 5
            exit 1
        fi
    fi

    echo "✅ Docker Engine está corriendo."
}

run_dev() {
    echo "🚀 Ejecutando en modo DESARROLLO..."
    check_docker_engine

    echo "🔄 Levantando contenedores con docker compose..."
    docker compose -f docker-compose.yml up --build -d || {
        echo "❌ Fallo al levantar docker compose"
        sleep 5
        exit 1
    }

    # Configuramos trap para bajar los contenedores cuando termine este script
    trap "echo '🛑 Cerrando contenedores...'; docker compose down" EXIT

    echo "⚙️ Ejecutando npm run dev en Electron..."
    cd "$ELECTRON_DIR" || exit 1

    if [ "$(id -u)" -eq 0 ] && [ -n "$SUDO_USER" ]; then
        echo "📥 Instalando dependencias de Electron como usuario '$SUDO_USER'..."
        sudo -u "$SUDO_USER" bash -c "cd '$ELECTRON_DIR' && npm install"
        echo "⚠️ Ejecutando Electron como usuario '$SUDO_USER' para evitar errores de sandbox..."
        sudo -u "$SUDO_USER" bash -c "cd '$ELECTRON_DIR' && npm run dev"
    else
        npm install
        npm run dev
    fi
}

run_prod() {
    echo "🏁 Ejecutando en modo PRODUCCIÓN..."

    cd "$ELECTRON_DIR" || exit 1

    echo "📦 Ejecutando npm run dist..."
    npm run dist || {
        echo "❌ Hubo algunos errores durante el empaquetamiento con npm run dist"
        sleep 5
        exit 1
    }
    echo "✅ Aplicación empaquetada con éxito."
}

main() {
    echo "📁 Proyecto raíz: $ROOT_DIR"
    read -p "¿En qué modo querés ejecutar el proyecto? (dev/prod): " mode

    if [[ "$mode" == "dev" ]]; then
        run_dev
    elif [[ "$mode" == "prod" ]]; then
        run_prod
    else
        echo "❌ Modo no reconocido: $mode"
        sleep 5
        exit 1
    fi
}

main
