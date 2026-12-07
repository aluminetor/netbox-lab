#!/usr/bin/env bash
set -euo pipefail
umask 077
root="$(cd -- "$(dirname -- "$0")" && pwd)"
runtime="$root/.runtime"
upstream="$runtime/netbox-docker"
tag=5.1.2
revision=43db6086490e3914816f33ecccd318416a34bfb6
project=aiops-netbox-lab

die() { printf '%s\n' "$*" >&2; exit 1; }
check_upstream() {
  [[ -d "$upstream/.git" ]] || die "Primero ejecuta: bash lab.sh init"
  [[ "$(git -C "$upstream" rev-parse HEAD)" == "$revision" ]] || die "El checkout no coincide con la versión fijada."
  [[ -z "$(git -C "$upstream" status --porcelain)" ]] || die "El checkout de NetBox Docker tiene cambios locales."
}
compose() {
  check_upstream
  [[ -s "$runtime/lab.env" ]] || die "Falta el archivo de secretos. Ejecuta: bash lab.sh init"
  # Evita que valores heredados del shell reemplacen los generados para este lab.
  env -u LAB_DB_PASSWORD -u LAB_REDIS_PASSWORD -u LAB_REDIS_CACHE_PASSWORD \
    -u LAB_SECRET_KEY -u LAB_API_PEPPER \
    docker compose --project-name "$project" --project-directory "$upstream" \
    --env-file "$runtime/lab.env" -f "$upstream/docker-compose.yml" \
    -f "$root/compose.lab.yml" "$@"
}

case "${1:-}" in
  init)
    command -v git >/dev/null || die "Falta Git."
    command -v openssl >/dev/null || die "Falta OpenSSL."
    mkdir -p "$runtime"
    chmod 700 "$runtime"
    if [[ ! -d "$upstream/.git" ]]; then
      git clone --quiet --depth 1 --branch "$tag" \
        https://github.com/netbox-community/netbox-docker.git "$upstream"
    fi
    check_upstream
    # El contenedor usa un UID distinto. Solo se comparte la configuración
    # pública y versionada del upstream; .runtime y lab.env siguen privados.
    chmod a+rx -- "$upstream/configuration"
    chmod a+r -- "$upstream"/configuration/*.py
    if [[ ! -s "$runtime/lab.env" ]]; then
      tmp="$(mktemp "$runtime/.lab.env.XXXXXX")"
      trap 'rm -f -- "$tmp"' EXIT
      for key in LAB_DB_PASSWORD LAB_REDIS_PASSWORD LAB_REDIS_CACHE_PASSWORD LAB_SECRET_KEY LAB_API_PEPPER; do
        value="$(openssl rand -hex 32)"
        printf '%s=%s\n' "$key" "$value" >> "$tmp"
      done
      mv -- "$tmp" "$runtime/lab.env"
    fi
    printf 'NetBox Docker %s preparado. Los secretos permanecen en este equipo.\n' "$tag"
    ;;
  validate) compose config --quiet ;;
  start) compose up -d --wait --wait-timeout 600 ;;
  status) compose ps ;;
  logs) compose logs --tail 80 netbox ;;
  admin) compose exec netbox /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py createsuperuser ;;
  seed) compose exec -T netbox /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py \
    shell --no-startup --no-imports --interface python < "$root/seed.py" ;;
  stop) compose stop ;;
  *) die "Uso: bash lab.sh {init|validate|start|status|logs|admin|seed|stop}" ;;
esac
