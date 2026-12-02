# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183

# --- Dépendances ---------------------------------------------------------------
FROM node:24-alpine@sha256:da569d43a16b0fb87cfd57abdbf55e8bf7175a19683ebca4328bbddb68061a4c AS deps
WORKDIR /app
COPY package.json package-lock.json* ./
RUN --mount=type=cache,target=/root/.npm \
    if [ -f package-lock.json ]; then npm ci; else npm install; fi

# --- Dev : serveur Vite avec rechargement à chaud --------------------------------
FROM deps AS dev
COPY . .
CMD ["npm", "run", "dev"]

# --- Build ---------------------------------------------------------------------
FROM deps AS build
COPY . .
RUN npm run build

# --- Prod : fichiers statiques servis par nginx (proxy /api vers le backend) ---
FROM nginx:alpine@sha256:7fc0fb4af7bf006aeb31aea88069976060f8f0a0a86b667126742cc17f4e31ae AS prod
# Correctifs de sécurité publiés depuis la construction de l'image de base (scan Trivy en CI).
RUN apk upgrade --no-cache
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
