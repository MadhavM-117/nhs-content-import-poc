FROM python:3.11-bookworm as production

ARG POETRY_VERSION=1.8.5

ENV VIRTUAL_ENV=/venv
ENV PATH=$VIRTUAL_ENV/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=nhs.settings.production \
    PORT=8000

RUN useradd nhs --create-home && mkdir /app $VIRTUAL_ENV && chown -R nhs /app $VIRTUAL_ENV

WORKDIR /app

# Install Poetry
RUN pip install --no-cache poetry==${POETRY_VERSION}

USER nhs

# Create virtualenv and install dependencies
RUN python -m venv $VIRTUAL_ENV
COPY --chown=nhs pyproject.toml poetry.lock* ./
RUN pip install --no-cache --upgrade pip && \
    poetry install --no-root && \
    rm -rf $HOME/.cache

# Copy application code
COPY --chown=nhs . .

# Collect static files
RUN SECRET_KEY=none python manage.py collectstatic --noinput --clear

EXPOSE 8000

CMD gunicorn nhs.wsgi:application

# Development target
FROM production as dev

USER root

# Install psql for dbshell
RUN apt-get update --yes --quiet && apt-get install --yes --quiet --no-install-recommends \
    postgresql-client \
    && apt-get autoremove && rm -rf /var/lib/apt/lists/*

USER nhs

# Install dev dependencies
RUN poetry install --no-root

CMD tail -f /dev/null
