"""Carga datos ficticios únicamente en la instancia identificada como AIOPS Lab."""
from django.conf import settings
from django.db import connection, transaction

from circuits.models import Circuit, CircuitTermination, CircuitType, Provider
from dcim.models import (
    Cable, Device, DeviceRole, DeviceType, Interface, Location, Manufacturer,
    PowerPanel, Rack, Region, Site, SiteGroup,
)
from ipam.models import IPAddress, Prefix, VLAN, VLANGroup
from tenancy.models import Tenant
from vpn.models import Tunnel


def saved(model, /, **fields):
    obj = model(**fields)
    obj.full_clean()
    obj.save()
    return obj


def seed():
    if settings.BANNER_TOP != "AIOPS · LABORATORIO · DATOS FICTICIOS":
        raise SystemExit("No es la instancia AIOPS Lab; no se escribió nada.")

    with transaction.atomic():
        # Serializa dos ejecuciones simultáneas de esta misma carga.
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [824533011])
        if Tenant.objects.filter(slug="lab-operaciones").exists():
            print("La carga lab-operaciones ya existe. No se modificó ningún registro.")
            return

        tenant = saved(Tenant, name="LAB Operaciones", slug="lab-operaciones")
        region = saved(Region, name="LAB Región Andina", slug="lab-region-andina")
        group = saved(SiteGroup, name="LAB Zona Piloto", slug="lab-zona-piloto")
        central = saved(Site, name="LAB Central", slug="lab-central",
                        region=region, group=group, tenant=tenant)
        branch = saved(Site, name="LAB Planta Norte", slug="lab-planta-norte",
                       region=region, group=group, tenant=tenant)
        room = saved(Location, name="Sala Técnica", slug="sala-tecnica", site=branch)
        rack = saved(Rack, name="LAB-R01", site=branch, location=room,
                     tenant=tenant, u_height=12)
        saved(PowerPanel, name="LAB-Tablero-01", site=branch, location=room)

        manufacturer = saved(Manufacturer, name="LAB Fabricante", slug="lab-fabricante")
        router_role = saved(DeviceRole, name="LAB Router", slug="lab-router", color="2196f3")
        switch_role = saved(DeviceRole, name="LAB Switch", slug="lab-switch", color="4caf50")
        router_type = saved(DeviceType, manufacturer=manufacturer, model="LAB-RTR-1U",
                            slug="lab-rtr-1u", u_height=1)
        switch_type = saved(DeviceType, manufacturer=manufacturer, model="LAB-SW-1U",
                            slug="lab-sw-1u", u_height=1)
        router = saved(Device, name="LAB-RTR-01", device_type=router_type, role=router_role,
                       site=branch, location=room, rack=rack, position=10, face="front",
                       tenant=tenant, status="active")
        switch = saved(Device, name="LAB-SW-01", device_type=switch_type, role=switch_role,
                       site=branch, location=room, rack=rack, position=9, face="front",
                       tenant=tenant, status="active")
        wan = saved(Interface, device=router, name="wan0", type="1000base-t")

        vlans = saved(VLANGroup, name="LAB Planta Norte VLANs", slug="lab-planta-norte-vlans",
                      scope=branch)
        vlan = saved(VLAN, name="LAB Telemetría", vid=110, group=vlans, tenant=tenant)
        saved(Prefix, prefix="192.0.2.0/24", scope=branch, vlan=vlan, tenant=tenant)
        lan = saved(Interface, device=router, name="lan0", type="1000base-t",
                    mode="access", untagged_vlan=vlan)
        uplink = saved(Interface, device=switch, name="uplink0", type="1000base-t",
                       mode="access", untagged_vlan=vlan)
        saved(IPAddress, address="192.0.2.10/24", tenant=tenant, assigned_object=lan,
              dns_name="router.lab.example")
        saved(Cable, label="LAB-CABLE-LAN", tenant=tenant, a_terminations=[lan],
              b_terminations=[uplink])

        provider = saved(Provider, name="LAB Operador Andino", slug="lab-operador-andino")
        circuit_type = saved(CircuitType, name="Internet dedicado", slug="lab-internet-dedicado")
        circuit = saved(Circuit, cid="LAB-CIR-001", provider=provider, type=circuit_type,
                        tenant=tenant, status="active")
        a = saved(CircuitTermination, circuit=circuit, term_side="A", termination=branch)
        saved(CircuitTermination, circuit=circuit, term_side="Z", termination=central)
        saved(Cable, label="LAB-CABLE-WAN", tenant=tenant, a_terminations=[a],
              b_terminations=[wan])

        saved(Tunnel, name="LAB-VPN-Planta-Central", encapsulation="ipsec-tunnel",
              status="planned", tenant=tenant,
              description="Sólo inventario: el túnel no se aprovisiona.")
    print("Carga ficticia creada. Empieza por el circuito LAB-CIR-001.")


seed()
