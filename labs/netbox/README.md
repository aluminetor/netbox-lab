# AIOPS · NetBox de práctica

Una instancia real de [NetBox Community](https://github.com/netbox-community/netbox) con infraestructura inventada. Replica el recorrido de trabajo de telecomunicaciones, no una instalación empresarial ni sus datos. Usa NetBox **v4.7.6** sobre [NetBox Docker 5.1.2](https://github.com/netbox-community/netbox-docker/releases/tag/5.1.2), con PostgreSQL, Valkey y un worker. No requiere compilar NetBox ni modificar su código.

## Ciclo 5 · Docker aplicado al VPS

Trabaja un paso a la vez. Los comandos de despliegue son para **el VPS de práctica**, no para equipos de la empresa. El proyecto Compose se llama `aiops-netbox-lab` y guarda sus datos en volúmenes propios.

1. En el VPS, comprueba `docker compose version` y luego los recursos con `free -h` y `df -h /`. El primer arranque migra la base de datos; no despliegues Grafana ni n8n a la vez en el VPS de 1 vCPU y 4 GB. Si tu cuenta requiere privilegios para Docker, usa el método que ya validaste en el ciclo; no cambies grupos ni permisos para este ejercicio.
2. Descarga la rama y entra al laboratorio:

   ```bash
   git clone --single-branch --branch lab/netbox https://github.com/aluminetor/AIOPS.git aiops-netbox
   cd aiops-netbox/labs/netbox
   ```

3. Ejecuta `bash lab.sh init` para descargar el despliegue fijado y generar secretos únicos en `.runtime/`. Luego ejecuta `bash lab.sh validate` para validar Compose sin imprimir secretos. No compartas ese directorio ni lo borres si ya inicializaste los volúmenes.
4. Ejecuta `bash lab.sh start`; espera a que los servicios estén sanos. Comprueba con `bash lab.sh status`. La publicación debe mostrar **127.0.0.1:8000->8080/tcp** para NetBox; PostgreSQL y Valkey no deben publicar puertos. Si el inicio falla, mira `bash lab.sh logs` y no borres volúmenes para reintentar.
5. Ejecuta `bash lab.sh admin` y crea tu usuario de práctica. Después, `bash lab.sh seed` carga inventario sintético. La carga usa una transacción y omite una segunda ejecución si ya existe el inquilino del laboratorio.
6. Desde **PowerShell en Windows**, reemplaza `USUARIO@HOST` por tu acceso SSH habitual y mantén la ventana abierta:

   ```powershell
   ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8000:127.0.0.1:8000 USUARIO@HOST
   ```

   `-N` abre solo el túnel y `-L` conecta el puerto local 8000 con el 8000 del VPS. Abre [http://127.0.0.1:8000/](http://127.0.0.1:8000/) en Windows. No abras puertos en UFW ni en Hostinger. Si terminas la sesión de práctica, `bash lab.sh stop` detiene los contenedores sin borrar el inventario.

## Primer caso: «La planta perdió conectividad»

| Módulo | Qué encontrarás y qué comprobar |
|---|---|
| Organización | Dos sedes ficticias, un grupo de sitios, una región, una sala técnica y un inquilino. Abre **LAB Planta Norte** y sigue sus relaciones. |
| Circuitos | Abre **LAB-CIR-001**: proveedor, tipo, estado, inquilino y extremos A/Z. Sigue el cable del lado A hasta el puerto `wan0` del router. |
| Bastidores, dispositivos y conexiones | En **LAB-R01**, localiza el router en la U10 y el switch en la U9. El cable LAN une `lan0` con `uplink0`. |
| IPAM | Consulta la VLAN 110, su grupo, el prefijo de documentación `192.0.2.0/24` y la IP `192.0.2.10/24` asignada a `lan0`. Las IP de ejemplo no se configuran en el VPS. |
| VPN | El túnel **LAB-VPN-Planta-Central** está planeado; se documenta, no se establece. |
| Potencia | El tablero **LAB-Tablero-01** queda como punto de partida para modelar la alimentación del bastidor. |
| Personalización y contactos | Ejercicio: crea las opciones Alta, Media y Baja para un campo **Criticidad operativa** en Sitios. Agrega un contacto ficticio con rol Soporte en sitio. No cargues contactos reales. |

**Validación funcional:** desde el circuito debes poder llegar al sitio, al puerto WAN y al rack. Desde IPAM, vuelve al puerto LAN y a su dispositivo. Los estados de NetBox describen el inventario; no demuestran que el enlace esté arriba. No incluye plugins empresariales, monitoreo ni integraciones. El siguiente ejercicio puede cruzar los registros con una alerta ficticia de latencia y, más adelante, leerlos desde la API con permisos de solo lectura.

La composición y el aislamiento del puerto se validaron fuera del VPS. El arranque y la carga inicial aún deben verificarse en el VPS.
