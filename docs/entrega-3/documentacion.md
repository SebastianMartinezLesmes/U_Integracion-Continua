# Proyecto de software basado en herramientas de integración continua
## Entrega 3 – Semana 7: Plataforma integrada con contenedores, Jenkins, Travis CI y Codeship

**Módulo:** Énfasis Profesional I (Integración Continua) · **Institución:** Politécnico Grancolombiano · **Año:** 2026
**Repositorio:** https://github.com/SebastianMartinezLesmes/U_Integracion-Continua
**Integrantes:** Sebastián Martínez Lesmes, Juan Martínez Lesmes, Duban José Vargas Salas, Edward Reyes Corredor *(ajustar a la lista oficial del grupo)*

## 1. Introducción

Esta entrega consolida el proyecto en una plataforma de software totalmente integrada con contenedores Docker, Jenkins, Travis CI y Codeship, según lo exigido para las semanas 7 y 8. Además documenta el historial de cambios, las sugerencias para la solución de problemas, las responsabilidades del equipo y sus opiniones.

La entrega 1 dejó dos servicios Flask comunicados en una red Docker; la entrega 2 incorporó Jenkins. En esta entrega se agregan pruebas automatizadas y una prueba de humo compartidas por todos los pipelines, de modo que cada herramienta valide exactamente lo mismo y los resultados sean comparables.

## 2. Objetivos

**General:** integrar la plataforma de software con contenedores, Jenkins, Travis CI y Codeship, y consolidar su documentación técnica.

**Específicos:**
1. Mantener los dos servicios contenerizados y comunicados por la red `red-integracion`.
2. Agregar pruebas unitarias y una prueba de humo reutilizables en cualquier herramienta de CI.
3. Configurar pipelines en Jenkins, Travis CI, Codeship y GitHub Actions.
4. Registrar el historial de cambios del repositorio.
5. Consolidar problemas encontrados, soluciones, responsabilidades y opiniones.

## 3. Arquitectura final

```text
Desarrollador → GitHub ─┬→ GitHub Actions ─┐
                        ├→ Travis CI ──────┤
                        ├→ Codeship ───────┼→ pruebas unitarias → build → up --wait → prueba de humo
                        └→ Jenkins (contenedor, :8080) ┘
                                                   │
                                  red-integracion (bridge)
                              ┌────────────┴────────────┐
                        Servicio 1 :5000  ⇄ HTTP ⇄  Servicio 2 :5001
```

| Componente | Función | Puerto |
|---|---|---|
| Servicio 1 | API principal (`/`, `/api/info`, `/api/saludo`, `/api/version`, `/health`) | 5000 |
| Servicio 2 | API consumidora (`/`, `/api/comunicacion`, `/api/estado-general`, `/health`) | 5001 |
| Jenkins | Servidor de CI en contenedor con Docker CLI y acceso a `docker.sock` | 8080 |
| Travis CI / Codeship / GitHub Actions | Servicios de CI externos conectados al repositorio | N/A |

## 4. Cambios realizados al programa en esta entrega

| Área | Cambio | Motivo |
|---|---|---|
| Servicio 1 | Nuevo endpoint `/api/version` (versión y herramienta de CI que construyó la imagen, vía `APP_VERSION` y `CI_PROVIDER`). | Evidenciar qué herramienta produjo cada despliegue. |
| Servicio 2 | Nuevo endpoint `/api/estado-general` que consolida salud y versión del Servicio 1; responde 503 si el Servicio 1 no está disponible. | Verificar la integración completa con una sola consulta. |
| `tests/` | 12 pruebas unitarias con `unittest`, con simulación de `requests` para probar éxito y fallo de la comunicación. | Detectar errores antes de construir imágenes. |
| `scripts/smoke_test.py` | Prueba de humo que espera a los servicios y valida 5 comprobaciones; sale con código 1 si alguna falla. | Misma validación en las cuatro herramientas. |
| `docker/tests/Dockerfile` | Imagen que ejecuta las pruebas durante el build; si fallan, el build falla. | Probar sin instalar Python en el runner. |
| `docker-compose.yml` | Variables `APP_VERSION` y `CI_PROVIDER` con valores por defecto. | Trazabilidad por herramienta. |
| `Jenkinsfile` | Etapa de pruebas unitarias, versión por `BUILD_NUMBER`, parámetro `LIMPIAR_AL_FINALIZAR`, tiempo máximo de 20 min, logs en fallo y prueba de integración dentro de la red Docker. | Pipeline más robusto sin perder el comportamiento de la entrega 2 (no eliminar contenedores por defecto). |
| `.travis.yml` | Pipeline nuevo: pruebas, build, `up --wait`, prueba de humo y limpieza. | Requisito de Travis CI. |
| `codeship-services.yml`, `codeship-steps.yml` | Configuración Codeship Pro nueva: servicios, pruebas e integración. | Requisito de Codeship. |
| `.github/workflows/ci.yml` | Reescrito en 5 jobs encadenados (validación, pruebas, integración, imagen de Jenkins y publicación en GHCR). Ver sección 6. | Que GitHub Actions cubra las etapas de Jenkins, Travis CI y Codeship y sea la vía de ejecución verificable. |
| `.gitattributes`, `.dockerignore` | Fin de línea LF forzado y exclusión de archivos innecesarios del contexto de build. | Evitar fallos por CRLF y builds lentos. |
| `docker/servicio-*/app.py` | Eliminadas las copias obsoletas (los Dockerfile usan `src/`). | Evitar editar un archivo que no se despliega. |
| `README.md` | Enlaces corregidos, tabla de pipelines y comandos de prueba. | Los enlaces apuntaban a rutas inexistentes (`Docs/Documentacion_N.md`). |

## 5. Integración por herramienta

**Contenedores (Docker y Compose).** Cada servicio tiene su Dockerfile, healthcheck y política `restart: unless-stopped`. El Servicio 2 depende de que el Servicio 1 esté `healthy` y lo encuentra por nombre de servicio (`http://servicio-1:5000`), nunca por `localhost`.

**Jenkins.** Se levanta con `docker compose -f docker-compose.jenkins.yml up -d --build` y se accede en `http://localhost:8080`. Crear un *Pipeline* con "Pipeline script from SCM" apuntando al repositorio y a la rama `master`. Etapas: Checkout, Validación, Pruebas unitarias, Construcción, Ejecución, Pruebas de integración y Verificación final.

**Travis CI.** Se activa el repositorio en Travis CI y el archivo `.travis.yml` se ejecuta en cada push a `master`, `main` o `develop`. Ejecuta las pruebas en el runner y después construye y valida la plataforma con Docker.

**Codeship.** `codeship-services.yml` define los servicios `servicio-1`, `servicio-2`, `pruebas` e `integracion`; `codeship-steps.yml` ejecuta las pruebas y la prueba de humo. Importante: según CloudBees, Codeship fue discontinuado el 31 de enero de 2026 y ya no admite nuevos registros, por lo que la ejecución real no es posible hoy. Se conserva la configuración como entregable y se sustenta la integración con GitHub Actions (sección 6), que ejecuta los mismos pasos, o con CloudBees Unify, sucesor oficial.

**GitHub Actions.** Es la vía principal de ejecución y evidencia; se describe en detalle en la sección 6.

## 6. GitHub Actions como vía principal de integración

**Por qué.** Codeship fue discontinuado, Travis CI depende de créditos y Jenkins exige tener un servidor propio encendido. GitHub Actions funciona directamente sobre el repositorio, sin infraestructura adicional ni costo para este proyecto. Por eso se reconfiguró `.github/workflows/ci.yml` para que reproduzca, en un solo workflow, lo que hacen las otras tres herramientas. Las configuraciones de Jenkins, Travis CI y Codeship se conservan en el repositorio como parte del entregable.

**Cambios necesarios en el workflow**

| Movimiento | Detalle |
|---|---|
| Jobs encadenados con `needs` | Si falla la validación no se ejecutan las pruebas, y si fallan las pruebas no se construyen contenedores. |
| Validación de las otras herramientas | Se valida `docker-compose.jenkins.yml` y la sintaxis de `.travis.yml`, `codeship-services.yml` y `codeship-steps.yml`, y se comprueba que existan `Jenkinsfile` y los scripts. |
| Pruebas en dos modos | En el runner (como Travis CI) y dentro de un contenedor con `docker/tests/Dockerfile` (como Jenkins y Codeship). |
| `docker compose up -d --wait` | Espera a que ambos servicios estén `healthy` antes de probar; elimina la condición de carrera de la versión anterior. |
| Prueba de humo | Ejecuta `scripts/smoke_test.py`, el mismo script de las otras herramientas, y publica su resultado en el resumen del job. |
| Imagen de Jenkins | Construye `docker/jenkins/Dockerfile`, de modo que un error en esa imagen se detecta sin tener Jenkins levantado. |
| Evidencia automática | Resumen del job (`GITHUB_STEP_SUMMARY`) y logs de los contenedores como artefacto descargable, incluso si el job falla. |
| Versionado | `APP_VERSION=3.0.<run_number>` y `CI_PROVIDER=github-actions`, visibles en `/api/version`. |
| Control de ejecuciones | `concurrency` cancela ejecuciones antiguas de la misma rama; `permissions: contents: read` aplica el mínimo privilegio. |
| Entrega continua | Solo en un push a `master` o `main`, publica las imágenes en GitHub Container Registry (`ghcr.io`) con la versión y `latest`. |

**Equivalencia entre herramientas**

| Etapa | Jenkins | Travis CI | Codeship | GitHub Actions |
|---|---|---|---|---|
| Validar configuración | Validación | `before_script` | N/A | Job 1 |
| Pruebas unitarias | Pruebas unitarias | `script` (paso 1) | Servicio `pruebas` | Job 2 |
| Construir imágenes | Construcción | `script` (paso 2) | Servicios `servicio-1` y `servicio-2` | Job 3 |
| Levantar plataforma | Ejecución | `up -d --wait` | `depends_on` | Job 3 |
| Prueba de integración | Pruebas de integración | `smoke_test.py` | Servicio `integracion` | Job 3 |
| Logs en fallo | `post failure` | `after_failure` | N/A | Artefacto de logs |
| Limpieza | Parámetro `LIMPIAR_AL_FINALIZAR` | `after_script` | Automática | `down -v` |
| Publicación de imágenes | No incluida | No incluida | No incluida | Job 5 |

**Flujo del workflow**

![Flujo de integración y entrega continua en GitHub Actions](./imagenes/flujo-github-actions.png)

*Figura 1. Jobs del workflow y su relación con Jenkins, Travis CI y Codeship. Las flechas continuas indican el orden de ejecución (`needs`); las punteadas, la configuración equivalente que el job 1 valida. El archivo editable es [`imagenes/flujo-github-actions.svg`](./imagenes/flujo-github-actions.svg).*

Resumen del orden: `validacion` → `pruebas` → `integracion`; `validacion` → `jenkins-imagen`; y `publicar` solo cuando `integracion` y `jenkins-imagen` terminan bien y el push es a `master` o `main`.

**Cómo activarlo y obtener la evidencia**
1. Hacer commit de los cambios y `git push` a `develop` o `master`; el workflow arranca solo. También se puede lanzar manualmente en *Actions → CI-CD Plataforma Integrada → Run workflow*.
2. Verificar en *Settings → Actions → General → Workflow permissions* que el `GITHUB_TOKEN` permita escritura; solo es necesario para el job 5.
3. Abrir la ejecución y capturar: los cinco jobs en verde, el resumen con la prueba de humo (5 de 5) y los logs en la sección *Artifacts*.
4. Tras un push a `master`, confirmar las imágenes en la pestaña *Packages* del repositorio.
5. Para mostrar la trazabilidad, consultar `/api/version` y comprobar que `construido_por` indica `github-actions` o la herramienta que corresponda.

**Limitaciones.** El workflow no se ha ejecutado todavía en GitHub; solo se validó su sintaxis. El job de la imagen de Jenkins depende de que el Dockerfile de la entrega 2 siga construyendo, y si falla se corrige ese archivo y no el workflow. Los jobs de Jenkins, Travis CI y Codeship no se ejecutan en Actions: se validan y se replican, pero cada uno solo corre en su propia plataforma.

## 7. Historial de cambios

Tomado de `git log` del repositorio (zona horaria UTC-5).

| Fecha | Commit | Cambio | Entrega |
|---|---|---|---|
| 2026-11-08 | `4562b15` | Commit inicial del repositorio. | 1 |
| 2026-11-08 | `3ca00a2` | Corrección del título en el README. | 1 |
| 2026-11-08 | `76b47c8` | Modelo base de Docker: dos servicios Flask, Dockerfiles, Compose y workflow de GitHub Actions. Las ramas `feature/richard`, `feature/esteban`, `feature/duban` y `feature/cristian` apuntan a este commit. | 1 |
| 2026-11-08 | `c000445`, `a6fc52f`, `3c8ae0e` | Imágenes de evidencia (arquitectura y distribución de ramas). El mismo cambio aparece en `develop` (`a6fc52f`) y en `feature/juan` (`3c8ae0e`). | 1 |
| 2026-11-22 | `12544bc` | Servicios operativos en 5000 y 5001 con comunicación; incorpora `Jenkinsfile`, `docker-compose.jenkins.yml` y el Dockerfile de Jenkins. | 2 |
| 2026-11-22 | `d5fc2bf` | Botones de navegación entre documentos y documentación de la entrega 2. | 2 |
| 2026-11-23 | `3c19525` | Pipeline de Jenkins deja de eliminar los contenedores al terminar. | 2 |
| Entrega 3 | *(pendiente de commit)* | Cambios de la sección 4: pruebas, prueba de humo, Travis CI, Codeship, mejoras a Jenkins y Actions, correcciones de documentación. | 3 |

**Observación de proceso:** todos los commits de `master` figuran a nombre de un solo autor y las ramas por integrante no recibieron commits propios (cuatro apuntan al mismo commit). Para que el historial refleje el trabajo de cada persona, se recomienda que cada integrante trabaje en su rama `feature/*` y que los cambios lleguen a `develop` y `master` mediante pull requests.

## 8. Pruebas y evidencias

**Verificado durante la preparación de esta entrega** (entorno Python sin Docker):

| Verificación | Resultado |
|---|---|
| 12 pruebas unitarias (`python -m unittest discover -s tests -t . -v`) | 12 de 12 exitosas |
| Prueba de humo con ambos servicios en ejecución | 5 de 5 comprobaciones exitosas, código de salida 0 |
| Prueba de humo con el Servicio 1 detenido | Falla con código de salida 1, como se espera |
| Validación sintáctica de los cinco archivos YAML (incluido el nuevo workflow) | Correcta |

**Pendiente de ejecución por el equipo** (requiere Docker y cuentas en cada plataforma; adjuntar captura y enlace al build):

| Evidencia | Herramienta | Estado |
|---|---|---|
| `docker compose up -d --wait` con ambos servicios `healthy` | Docker | Pendiente |
| Build exitoso con etapa "Pruebas unitarias" | Jenkins | Pendiente |
| Build exitoso con enlace al job | Travis CI | Pendiente |
| Configuración presentada y justificación de la discontinuación | Codeship | Pendiente |
| Cinco jobs en verde, resumen de la prueba de humo y artefacto de logs | GitHub Actions | Pendiente |
| Imágenes publicadas en la pestaña Packages | GitHub Actions (job 5) | Pendiente |
| Respuesta de `/api/estado-general` mostrando `construido_por` | Cualquiera | Pendiente |

## 9. Problemas frecuentes y sugerencias de solución

| Problema | Causa probable | Solución sugerida |
|---|---|---|
| `Connection refused` entre servicios | Se usó `localhost` dentro del contenedor | Usar `http://servicio-1:5000`; `localhost` es el propio contenedor. |
| El Servicio 2 falla justo después de `up -d` | El Servicio 1 aún no está listo | Usar `docker compose up -d --wait` y `depends_on` con `service_healthy`. |
| `port is already allocated` (5000, 5001, 8080) | Otro proceso o contenedor usa el puerto | `docker compose ps -a`, detener el anterior o cambiar el puerto externo. |
| Jenkins: `docker: not found` | La imagen oficial no trae Docker CLI | Usar `docker/jenkins/Dockerfile`, que copia el CLI y el plugin Compose. |
| Jenkins: `permission denied` sobre `docker.sock` | El usuario no tiene permiso sobre el socket | Mantener `user: root` en el Compose de Jenkins (entorno académico) o agregar el usuario al grupo `docker`. |
| Errores con `\r` en Dockerfile, YAML o Jenkinsfile | Fin de línea CRLF de Windows | `.gitattributes` fuerza LF; ejecutar `git add --renormalize .`. |
| Pasa en local y falla en CI | Versiones distintas de Python o dependencias | Las pruebas se ejecutan en `python:3.12-slim` con versiones fijadas en `requirements.txt`. |
| Cambios sin efecto en el despliegue | Copias obsoletas de `app.py` en `docker/` | Eliminadas; el único código válido está en `src/`. |
| Travis CI no inicia o se queda sin créditos | Travis CI usa un modelo de créditos con plan de prueba limitado | Revisar *Settings → Plan*; consultar beneficios de GitHub Education; si no hay créditos, usar GitHub Actions como evidencia equivalente. |
| Travis CI: `docker compose` no existe | Imagen del runner sin el plugin Compose v2 | Revisar la salida de `docker compose version` en el log; si falta, instalar el plugin o usar `docker-compose`. |
| Actions: el job `publicar` falla con `denied` | El `GITHUB_TOKEN` no puede escribir paquetes | Revisar *Workflow permissions*; el job ya declara `packages: write`. |
| Actions: el workflow no se ejecuta | La rama no está en `on.push.branches` | El workflow corre en `main`, `master` y `develop`; usar *Run workflow* para otras ramas. |
| Codeship no permite registrarse | Producto descontinuado el 31-ene-2026 | Documentar la configuración, explicar el motivo y demostrar la misma secuencia en GitHub Actions o CloudBees Unify. |

## 10. Responsabilidades del equipo

*Propuesta basada en la evidencia del repositorio; el grupo debe confirmarla o ajustarla.*

| Integrante | Responsabilidad |
|---|---|
| Sebastián Martínez Lesmes | Administración del repositorio, Docker/Compose, `Jenkinsfile` y GitHub Actions; autor de los commits de `master`. |
| Juan Martínez Lesmes | Servicio 1, pruebas unitarias y documentación de la entrega 1 (rama `feature/juan`). |
| Duban José Vargas Salas | Servicio 2, prueba de humo y revisión de la comunicación entre contenedores. |
| Edward Reyes Corredor | Configuración de Travis CI y Codeship, y recopilación de evidencias. |
| Todo el grupo | Revisión de pull requests, pruebas en sus equipos y sustentación. |

## 11. Opiniones

**Opinión técnica del grupo.**
- Docker resolvió el problema de "funciona en mi equipo": la misma imagen se usa en todas las herramientas.
- Jenkins ofrece el mayor control y requiere mantenimiento propio (contenedor, socket de Docker, plugins). Travis CI y Codeship exigen menos infraestructura, pero dependen de planes y créditos de terceros.
- La prueba de humo compartida permitió comparar las herramientas con el mismo criterio de éxito.
- El caso de Codeship muestra un riesgo real: depender de un servicio SaaS exige un plan de contingencia, y por eso la configuración se escribió sobre Docker para poder migrarla.
- Mejora pendiente: cobertura de pruebas, análisis estático y publicación de imágenes en un registro.

**Opinión individual** *(cada integrante debe redactar la suya, de 3 a 5 líneas: aprendizaje principal, mayor dificultad y qué haría diferente)*:

| Integrante | Opinión |
|---|---|
| Sebastián Martínez Lesmes | *[Completar]* |
| Juan Martínez Lesmes | *[Completar]* |
| Duban José Vargas Salas | *[Completar]* |
| Edward Reyes Corredor | *[Completar]* |

## 12. Conclusiones

La plataforma quedó configurada para ser construida, probada y validada por cuatro herramientas distintas a partir de un único conjunto de pruebas y de una misma definición de contenedores. Las pruebas y la prueba de humo se verificaron localmente; la ejecución en cada plataforma debe respaldarse con las evidencias de la sección 8. El historial muestra que el proyecto avanzó por entregas, pero que el trabajo colaborativo por ramas y pull requests debe reforzarse. Las mayores lecciones fueron usar nombres de servicio en lugar de `localhost`, esperar la salud de los contenedores antes de probar y no depender de una sola plataforma de CI.

## 13. Referencias

- Docker Docs: https://docs.docker.com/ y https://docs.docker.com/compose/
- Jenkins, documentación de Pipeline: https://www.jenkins.io/doc/book/pipeline/
- Travis CI, facturación y créditos: https://docs.travis-ci.com/user/billing-overview
- CloudBees CodeShip, aviso de fin de vida: https://docs.cloudbees.com/docs/cloudbees-codeship/latest/r1-codeship-retirement
- GitHub Actions: https://docs.github.com/es/actions
- GitHub Container Registry: https://docs.github.com/es/packages/working-with-a-github-packages-registry/working-with-the-container-registry
- Flask: https://flask.palletsprojects.com/
