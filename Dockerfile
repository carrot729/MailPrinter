FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    cups \
    ghostscript \
    python3 \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /app /data /var/spool/cups-epson

COPY cups/cupsd.conf /etc/cups/cupsd.conf
COPY ppd/MailPrinter.ppd /etc/cups/ppd/MailPrinter.ppd
COPY backend/mail-printer /usr/lib/cups/backend/mail-printer
RUN chmod 755 /usr/lib/cups/backend/mail-printer

COPY app/ /app/
COPY scripts/ /scripts/
RUN chmod +x /scripts/*.sh

EXPOSE 631

VOLUME ["/data"]

CMD ["/scripts/start.sh"]
