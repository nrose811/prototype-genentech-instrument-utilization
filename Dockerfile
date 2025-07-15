FROM nikolaik/python-nodejs:python3.11-nodejs18

# Deployment environment: production|local
ARG DEPLOYMENT_ENVIRONMENT=production

# Private Tetrascience PyPI repository details
ARG TS_PYPI_VIRTUAL_USER
# The token is passed in as the secret TS_PYPI_VIRTUAL_TOKEN

# Private Tetrascience NPM registry
ARG TS_NPM_VIRTUAL_REGISTRY
# NPM authentication is passed in as the secret TS_NPM_VIRTUAL_AUTH

# Setup env
ENV LANG C.UTF-8
ENV LC_ALL C.UTF-8
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONFAULTHANDLER 1

WORKDIR /app

RUN apt-get update && \
    apt-get install --no-install-recommends -y sudo nginx gcc supervisor git

RUN pip install --upgrade pip
RUN pip install --upgrade setuptools poetry

# Install the node heartbeat app
COPY .healthcheck .healthcheck
RUN --mount=type=secret,id=TS_NPM_VIRTUAL_AUTH \
    cd .healthcheck && \
    YARN_NPM_ALWAYS_AUTH=true \
    YARN_NPM_REGISTRY_SERVER=${TS_NPM_VIRTUAL_REGISTRY} \
    YARN_NPM_AUTH_IDENT=$(cat /run/secrets/TS_NPM_VIRTUAL_AUTH) \
    yarn install && yarn build

# Install python dependencies
COPY pyproject.toml poetry.lock ./
RUN --mount=type=secret,id=TS_PYPI_VIRTUAL_TOKEN \
    POETRY_HTTP_BASIC_TS_PYPI_VIRTUAL_USERNAME=${TS_PYPI_VIRTUAL_USER} \
    POETRY_HTTP_BASIC_TS_PYPI_VIRTUAL_PASSWORD=$(cat /run/secrets/TS_PYPI_VIRTUAL_TOKEN) \
    poetry install --only main --no-root

# Install the python app (this is done after the dependencies to avoid re-installing them
# on every change in the app code)
COPY ts_data_app_instrument_tracking ts_data_app_instrument_tracking
COPY images ./images/
COPY app.py app.py
RUN poetry install --only-root

COPY .streamlit/config-docker.toml .streamlit/config.toml
COPY conf/nginx.conf /etc/nginx/nginx.conf

# Copy all configuration files so they can be conditionally selected below
COPY conf conf

# Conditionally copy files depending on the deployment environment
RUN if [ "$DEPLOYMENT_ENVIRONMENT" = "production" ]; then \
        cp conf/supervisord.conf supervisord.conf; \
    elif [ "$DEPLOYMENT_ENVIRONMENT" = "local" ]; then \
        cp conf/supervisord-local.conf supervisord.conf; \
    else \
        echo "Invalid DEPLOYMENT_ENVIRONMENT: $DEPLOYMENT_ENVIRONMENT"; \
        exit 1; \
    fi

EXPOSE 80
CMD ["/usr/bin/supervisord", "-c", "supervisord.conf", "-n"]
