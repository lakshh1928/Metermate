FROM node:22-alpine AS builder

RUN corepack enable

WORKDIR /app
COPY package*.json pnpm-workspace.yaml pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend ./frontend
COPY public ./public
COPY index.html vite.config.js app.config.ts ./

RUN pnpm build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
