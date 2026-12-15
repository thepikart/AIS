FROM nginx:1.27-alpine
RUN apk add --no-cache openssl
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY web/ /usr/share/nginx/html/
# Certifikát podpísaný samým sebou vzniká pri štarte, nie je v image ani v repozitári (ADR-013).
CMD ["sh", "-c", "mkdir -p /etc/nginx/tls && openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 -keyout /etc/nginx/tls/key.pem -out /etc/nginx/tls/cert.pem 2>/dev/null && exec nginx -g 'daemon off;'"]
