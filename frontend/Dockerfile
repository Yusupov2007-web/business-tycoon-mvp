FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .

# Demo kirish uchun foydalanuvchi ID'si (faqat backendda DEV_MODE=true bo'lganda ishlaydi).
ARG VITE_DEV_USER_ID=1001
ENV VITE_DEV_USER_ID=$VITE_DEV_USER_ID
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
