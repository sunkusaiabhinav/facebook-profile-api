
# Stage 1: Build React application
FROM node:22-alpine AS build

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy application source code
COPY . .

# Backend API URL
ARG VITE_API_URL=http://localhost:8002
ENV VITE_API_URL=${VITE_API_URL}

# Build React application
RUN npm run build


# Stage 2: Serve React using Nginx
FROM nginx:alpine

# Copy production build files
COPY --from=build /app/dist /usr/share/nginx/html

# Expose Nginx port
EXPOSE 80

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
