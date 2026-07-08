FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    cups \
    ghostscript \
    python3 \
    python3-pip \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /app /data /var/spool/cups-epson

COPY app/requirements.txt /app/requirements.txt
RUN pip3 install --no-cache-dir -r /app/requirements.txt

COPY cups/cupsd.conf /etc/cups/cupsd.conf
COPY ppd/EpsonConnect.ppd /etc/cups/ppd/EpsonConnect.ppd
COPY backend/epson-bridge /usr/lib/cups/backend/epson-bridge
RUN chmod 755 /usr/lib/cups/backend/epson-bridge

COPY app/ /app/
COPY scripts/ /scripts/
RUN chmod +x /scripts/*.sh

EXPOSE 631 8080

VOLUME ["/data"]

CMD ["/scripts/start.sh"]
