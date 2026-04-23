def generate_dockerfile(service):

    service_type = service.get("type")

    # =========================
    # SPRING BOOT
    # =========================
    if service_type == "spring_boot":
        return """FROM openjdk:17-jdk-slim
WORKDIR /app
COPY target/*.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
"""

    # =========================
    # NODE
    # =========================
    if service_type in ["node", "react", "next", "angular"]:
        return """FROM node:18
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
CMD ["npm", "start"]
"""

    # =========================
    # DEFAULT
    # =========================
    return """FROM alpine:latest
CMD ["echo", "No Dockerfile template available"]
"""