FROM node:18-alpine as builder

WORKDIR /app

COPY ./frontend/package.json ./frontend/pnpm-lock.yaml* ./frontend/yarn.lock* ./frontend/package-lock.json* /app/

# Install dependencies based on lock file
RUN \
  if [ -f yarn.lock ]; then yarn --frozen-lockfile; \
  elif [ -f pnpm-lock.yaml ]; then pnpm install --frozen-lockfile; \
  else npm ci; \
  fi

COPY ./frontend /app

# Build the React app
RUN npm run build

FROM nginx:stable-alpine

# Copy custom nginx configuration
COPY ./docker/nginx.conf /etc/nginx/conf.d/default.conf

# Copy the built React app from the builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
