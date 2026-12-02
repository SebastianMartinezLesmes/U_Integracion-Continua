pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    parameters {
        booleanParam(
            name: 'LIMPIAR_AL_FINALIZAR',
            defaultValue: false,
            description: 'Si es verdadero, detiene y elimina los contenedores al terminar'
        )
    }

    environment {
        APP_VERSION = "3.0.${env.BUILD_NUMBER}"
        CI_PROVIDER = 'jenkins'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Obteniendo codigo del repositorio'
                checkout scm
            }
        }

        stage('Validacion') {
            steps {
                echo 'Validando herramientas y configuracion'
                sh 'docker --version'
                sh 'docker compose version'
                sh 'docker compose config -q'
            }
        }

        stage('Pruebas unitarias') {
            steps {
                echo 'Ejecutando pruebas unitarias dentro de un contenedor (falla el build si alguna prueba falla)'
                sh 'docker build -f docker/tests/Dockerfile -t u-ic-pruebas:${BUILD_NUMBER} .'
            }
        }

        stage('Construccion') {
            steps {
                echo 'Construyendo imagenes Docker'
                sh 'docker compose build'
            }
        }

        stage('Ejecucion') {
            steps {
                echo 'Iniciando servicios y esperando a que esten saludables'
                sh 'docker compose up -d --wait'
            }
        }

        stage('Pruebas de integracion') {
            steps {
                echo 'Prueba de humo dentro de la red de Docker (sin depender de localhost del host)'
                sh '''
                    docker compose exec -T servicio-2 python - <<'PY'
import json, urllib.request
base1 = "http://servicio-1:5000"
base2 = "http://localhost:5001"
def get(u):
    with urllib.request.urlopen(u, timeout=5) as r:
        return json.loads(r.read().decode())
assert get(base1 + "/health")["estado"] == "healthy"
assert get(base2 + "/health")["estado"] == "healthy"
assert get(base2 + "/api/comunicacion")["estado"] == "Exitoso"
est = get(base2 + "/api/estado-general")
assert est["estado"] == "Operativo", est
print("Integracion OK:", est["version_servicio_1"])
PY
                '''
            }
        }

        stage('Verificacion final') {
            steps {
                sh 'docker compose ps'
            }
        }
    }

    post {
        success {
            echo "Integracion continua completada (version ${env.APP_VERSION})"
        }

        failure {
            echo 'Se produjo un error en el pipeline: revisar los logs de los contenedores'
            sh 'docker compose logs --tail=100 || true'
        }

        always {
            sh 'docker compose ps || true'
            script {
                if (params.LIMPIAR_AL_FINALIZAR) {
                    echo 'Limpiando contenedores segun el parametro LIMPIAR_AL_FINALIZAR'
                    sh 'docker compose down -v || true'
                } else {
                    echo 'Los contenedores permanecen activos (LIMPIAR_AL_FINALIZAR=false)'
                }
            }
        }
    }
}
