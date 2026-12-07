# Ruta práctica: NetBox, SQL y Power BI

**Objetivo:** usar tu [NetBox de práctica](../labs/netbox/README.md) para documentar una red de telecomunicaciones, consultar su inventario con SQL y construir un tablero en Power BI. Toda la práctica usa datos ficticios. NetBox describe **cómo está documentada** la red; no mide por sí solo si un enlace está arriba.

## Semana 1 · Recorrer el inventario en NetBox

- Entra a tu instancia privada en Hostinger por el túnel SSH del laboratorio. Si ya está funcionando, no vuelvas a instalarla ni a cargar el inventario.
- Abre **Circuitos → Circuitos → `LAB-CIR-001`**. Identifica proveedor, tipo, inquilino, estado registrado y terminaciones A y Z. Desde el extremo A, sigue el cable hasta `wan0` de `LAB-RTR-01`.
- Desde el dispositivo, ubica la sede y el bastidor. En IPAM, encuentra la VLAN 110, el prefijo `192.0.2.0/24` y `192.0.2.10/24` en `lan0`. El puerto WAN del circuito y el puerto LAN de esa IP son distintos.
- **Entregable:** diagrama del recorrido y una nota sobre lo que no puedes concluir sin monitoreo.

## Semana 2 · Pasar el inventario a SQL

- Empieza copiando los datos ficticios a un CSV. Usa **una fila por circuito**, con `circuito_id`, `proveedor`, `tipo`, `estado_registrado`, `sede_a` y `sede_z`. Para este ejercicio usa identificadores únicos; si dos proveedores reutilizan un ID de circuito, identifica el registro por proveedor e ID.
- Agrega dos circuitos ficticios claramente marcados como ejemplos en el CSV, incluyendo uno con un extremo sin documentar. Guarda los valores desconocidos como `NULL` al importarlos, no como cero ni como «caído».
- Importa el CSV en una base **SQLite aparte** como tabla `circuitos`. No conectes Power BI ni tus consultas de práctica directamente al PostgreSQL interno de NetBox.
- **Consulta de ejemplo:** ¿cuántos circuitos hay por proveedor y cuántos tienen el extremo A documentado?

```sql
SELECT
    proveedor,
    COUNT(*) AS circuitos,
    COUNT(sede_a) AS circuitos_con_sede_a
FROM circuitos
GROUP BY proveedor
ORDER BY circuitos DESC, proveedor;
```

- **Entregable:** consulta SQL y tabla de resultados. Comprueba por qué `COUNT(*)` incluye circuitos sin sede A, pero `COUNT(sede_a)` no.

## Semana 3 · Hacer el tablero en Power BI

- En Power BI Desktop, importa el CSV. En Power Query, verifica los tipos, limpia espacios y conserva los valores sin documentar. Valida que haya una fila por circuito antes de calcular totales.
- Construye una tarjeta de **total de circuitos**, un gráfico por **proveedor** y una tabla por **sede A, tipo y estado registrado**. Agrega filtros por proveedor y sede. Si quieres mostrar la sede Z, rotúlala aparte: sumar ambos extremos como si fueran filas de circuitos duplicaría el total.
- Incluye una tarjeta de **circuitos con extremo A sin documentar**. Comprueba que las cifras sin filtros coincidan con SQL.
- **Entregable:** un tablero que responda «¿qué está documentado y qué falta?». No llames «disponibilidad» al porcentaje de circuitos en estado registrado «Activo».

## Semana 4 · Opcional: tickets simulados y API de solo lectura

- Crea otro CSV con tickets ficticios, uno por fila: `ticket_id`, `circuito_id`, `abierto_en`, `resuelto_en`. En Power BI, relaciona un circuito con muchos tickets. No dupliques filas del inventario para representar incidentes.
- Mide tickets abiertos y tiempo medio de resolución solo para tickets resueltos, con la unidad visible. Un ticket sin resolver no dura cero minutos. El tiempo de resolución de tickets tampoco equivale al tiempo real de caída.
- Cuando el flujo manual funcione, reemplaza la copia del CSV con una extracción de la API REST de **tu instancia privada**, usando permisos de solo lectura. Reutiliza el túnel y no guardes tokens en CSV, GitHub ni Power BI.
- **Entregable:** explicación de qué viene de NetBox, qué viene de tickets y qué necesitarías medir para estimar disponibilidad real.

## Bitácora

Para cada sesión, anota **pregunta, resultado y limitación**. Usa solo datos simulados; no subas inventarios, capturas ni credenciales de la empresa.
