# Imagen de pruebas: si alguna prueba falla, la construcción de la imagen falla.
# Se usa igual en Jenkins, Travis CI, Codeship y GitHub Actions.
FROM python:3.12-slim

WORKDIR /app

COPY docker/servicio-1/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/

# Las pruebas usan unittest (biblioteca estándar); pytest también las reconoce.
RUN python -m unittest discover -s tests -t . -v

CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"]
