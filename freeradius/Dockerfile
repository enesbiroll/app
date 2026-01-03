FROM freeradius/freeradius-server:3.2-alpine

# Install MySQL client and development libraries
RUN apk add --no-cache mysql-client mariadb-connector-c-dev curl

# Copy custom configuration
COPY mods-enabled/ /etc/freeradius/3.0/mods-enabled/
COPY sites-enabled/ /etc/freeradius/3.0/sites-enabled/
COPY clients.conf /etc/freeradius/3.0/clients.conf

# Expose RADIUS ports
EXPOSE 1812/udp 1813/udp

# Run FreeRADIUS in foreground
CMD ["freeradius", "-X"]