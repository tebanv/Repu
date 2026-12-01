# ==========================================
# ETAPA 1: Construcción (Build)
# ==========================================
FROM eclipse-temurin:23-jdk AS build

WORKDIR /home/gradle/project

# Gradle's Linux native platform library requires the C++ runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends wget unzip libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

ARG GRADLE_VERSION=9.2.1
RUN wget -q https://services.gradle.org/distributions/gradle-${GRADLE_VERSION}-bin.zip \
    && unzip -q gradle-${GRADLE_VERSION}-bin.zip \
    && mv gradle-${GRADLE_VERSION} /opt/gradle \
    && rm gradle-${GRADLE_VERSION}-bin.zip
ENV PATH="${PATH}:/opt/gradle/bin"

# Copiar archivos raíz de configuración de Gradle
COPY build.gradle settings.gradle main.gradle gradle.properties lombok.config ./

# Copiar los módulos de Clean Architecture
COPY applications ./applications
COPY domain ./domain
COPY infrastructure ./infrastructure
COPY deployment ./deployment

# Keep the build process unprivileged, matching the Gradle image's original user.
RUN groupadd --system gradle \
    && useradd --system --gid gradle --home-dir /home/gradle --create-home gradle \
    && chown -R gradle:gradle /home/gradle/project
USER gradle

# Construir el ejecutable bootJar sin daemon
RUN gradle clean bootJar --no-daemon

# ==========================================
# ETAPA 2: Ejecución (Runtime)
# ==========================================
FROM eclipse-temurin:23-jre

WORKDIR /app

# Copiar el JAR generado desde la etapa de compilación
COPY --from=build /home/gradle/project/applications/app-service/build/libs/*.jar app.jar

# El puerto interno será mapeado según corresponda en el docker-compose-apps.yaml
EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]