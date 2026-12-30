# Godot 4 (headless) + web export templates. Verified against the official SHA512-SUMS.
FROM python:3.12-slim

ARG GODOT_VERSION=4.7.2

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip fontconfig \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    base="https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable"; \
    editor="Godot_v${GODOT_VERSION}-stable_linux.x86_64.zip"; \
    tpz="Godot_v${GODOT_VERSION}-stable_export_templates.tpz"; \
    cd /tmp; \
    curl -fsSLO "$base/$editor"; \
    curl -fsSLO "$base/$tpz"; \
    curl -fsSLO "$base/SHA512-SUMS.txt"; \
    grep -E " ($editor|$tpz)\$" SHA512-SUMS.txt > sums; \
    test "$(wc -l < sums)" -eq 2; \
    sha512sum -c sums; \
    unzip -q "$editor"; \
    mv "Godot_v${GODOT_VERSION}-stable_linux.x86_64" /usr/local/bin/godot; \
    chmod +x /usr/local/bin/godot; \
    tdir="/root/.local/share/godot/export_templates/${GODOT_VERSION}.stable"; \
    mkdir -p "$tdir"; \
    unzip -q -j "$tpz" 'templates/web*' 'templates/version.txt' -d "$tdir"; \
    rm -rf /tmp/*

WORKDIR /project
ENTRYPOINT ["sh", "/project/docker/godot.sh"]
CMD ["help"]
