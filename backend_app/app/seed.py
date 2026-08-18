#!/usr/bin/env python3
"""Seed the database via the API (no direct SQL needed).
Run after the server is up: python -m app.seed
"""
import asyncio
import httpx

BASE = "http://localhost:8000"


async def seed():
    async with httpx.AsyncClient(base_url=BASE, timeout=30) as c:
        # ── Users ────────────────────────────────────────
        users = [
            {"username": "admin_carlos",  "full_name": "Carlos Ramírez",   "email": "carlos@inmobiliaria.co", "role": "admin"},
            {"username": "agente_laura",  "full_name": "Laura Mejía",      "email": "laura@inmobiliaria.co",  "role": "agent"},
            {"username": "analista_diego","full_name": "Diego Ospina",     "email": "diego@inmobiliaria.co",  "role": "analyst"},
        ]
        user_ids = []
        for u in users:
            r = await c.post("/users/", json=u)
            if r.status_code == 201:
                user_ids.append(r.json()["id"])
                print(f"  + user {u['username']}")
            else:
                # might already exist — fetch existing
                r2 = await c.get("/users/")
                for existing in r2.json():
                    if existing["username"] == u["username"]:
                        user_ids.append(existing["id"])
                        print(f"  ~ user {u['username']} (existing)")
                        break

        agent_id = user_ids[1] if len(user_ids) > 1 else user_ids[0]

        # ── Neighborhoods ────────────────────────────────
        neighborhoods = [
            {"name": "El Poblado",  "city": "Medellín", "commune": "Comuna 16",
             "coordinates": [[[-75.519, 6.200], [-75.505, 6.200], [-75.505, 6.213], [-75.519, 6.213], [-75.519, 6.200]]]},
            {"name": "Laureles",    "city": "Medellín", "commune": "Comuna 12",
             "coordinates": [[[-75.594, 6.240], [-75.582, 6.240], [-75.582, 6.251], [-75.594, 6.251], [-75.594, 6.240]]]},
            {"name": "Envigado",    "city": "Envigado",  "commune": None,
             "coordinates": [[[-75.587, 6.172], [-75.575, 6.172], [-75.575, 6.182], [-75.587, 6.182], [-75.587, 6.172]]]},
            {"name": "Sabaneta",    "city": "Sabaneta",  "commune": None,
             "coordinates": [[[-75.590, 6.151], [-75.580, 6.151], [-75.580, 6.161], [-75.590, 6.161], [-75.590, 6.151]]]},
            {"name": "Centro",      "city": "Medellín", "commune": "Comuna 10",
             "coordinates": [[[-75.574, 6.250], [-75.565, 6.250], [-75.565, 6.258], [-75.574, 6.258], [-75.574, 6.250]]]},
            {"name": "Belén",       "city": "Medellín", "commune": "Comuna 14",
             "coordinates": [[[-75.610, 6.235], [-75.598, 6.235], [-75.598, 6.247], [-75.610, 6.247], [-75.610, 6.235]]]},
        ]
        nb_ids = []
        for nb in neighborhoods:
            r = await c.post("/neighborhoods/", json=nb)
            if r.status_code == 201:
                nb_ids.append(r.json()["id"])
                print(f"  + neighborhood {nb['name']}")
            else:
                r2 = await c.get("/neighborhoods/")
                for existing in r2.json():
                    if existing["name"] == nb["name"]:
                        nb_ids.append(existing["id"])
                        print(f"  ~ neighborhood {nb['name']} (existing)")
                        break

        # ── Properties ───────────────────────────────────
        props = [
            {"name": "Torre Atlas El Poblado",           "property_type": "vivienda", "status": "en_venta",
             "developer": "Constructora Central", "address_full": "Cra 43A #1-50, El Poblado, Medellín",
             "neighborhood_id": nb_ids[0], "area_m2": 85, "rooms": 3, "bathrooms": 2, "parking": 1, "year_built": 2023,
             "latitude": 6.207, "longitude": -75.512, "created_by": agent_id},
            {"name": "Lote Campestre Llanogrande",        "property_type": "lote",     "status": "en_venta",
             "address_full": "Vía Llanogrande, El Poblado, Medellín",
             "neighborhood_id": nb_ids[0], "area_m2": 450,
             "latitude": 6.211, "longitude": -75.508, "created_by": agent_id},
            {"name": "Edificio Mirador Laureles",         "property_type": "vivienda", "status": "en_desarrollo",
             "developer": "Proyectos del Valle", "address_full": "Cra 45 #68-20, Laureles, Medellín",
             "neighborhood_id": nb_ids[1], "area_m2": 72, "rooms": 2, "bathrooms": 2, "parking": 1,
             "latitude": 6.245, "longitude": -75.588, "created_by": agent_id},
            {"name": "Local Comercial Parque Laureles",   "property_type": "comercial","status": "en_venta",
             "address_full": "Cra 44 #70-15, Laureles, Medellín",
             "neighborhood_id": nb_ids[1], "area_m2": 120, "bathrooms": 2, "parking": 3, "year_built": 2020,
             "latitude": 6.247, "longitude": -75.585, "created_by": agent_id},
            {"name": "Conjunto Residencial Envigado Verde","property_type": "vivienda", "status": "vendido",
             "developer": "Inmobiliaria Verde", "address_full": "Cra 34 #37-80, Envigado",
             "neighborhood_id": nb_ids[2], "area_m2": 65, "rooms": 2, "bathrooms": 1, "parking": 1, "year_built": 2022,
             "latitude": 6.177, "longitude": -75.581, "created_by": agent_id},
            {"name": "Altos de Sabaneta",                 "property_type": "vivienda", "status": "en_venta",
             "developer": "Constructora Sabaneta", "address_full": "Cra 70 #33-50, Sabaneta",
             "neighborhood_id": nb_ids[3], "area_m2": 95, "rooms": 3, "bathrooms": 2, "parking": 2, "year_built": 2024,
             "latitude": 6.156, "longitude": -75.585, "created_by": agent_id},
            {"name": "Oficina Centro Histórico",          "property_type": "oficina",  "status": "en_venta",
             "address_full": "Cra 50 #52-30, Centro, Medellín",
             "neighborhood_id": nb_ids[4], "area_m2": 55, "bathrooms": 1, "parking": 1, "year_built": 2019,
             "latitude": 6.254, "longitude": -75.570, "created_by": agent_id},
            {"name": "Proyecto Belén del Río",            "property_type": "vivienda", "status": "en_desarrollo",
             "developer": "Grupo Constructor del Valle", "address_full": "Cra 83 #37-40, Belén, Medellín",
             "neighborhood_id": nb_ids[5], "area_m2": 78, "rooms": 3, "bathrooms": 2, "parking": 1,
             "latitude": 6.241, "longitude": -75.604, "created_by": agent_id},
        ]
        prop_ids = []
        for p in props:
            r = await c.post("/properties/", json=p)
            if r.status_code == 201:
                prop_ids.append(r.json()["id"])
                print(f"  + property {p['name']}")
            else:
                print(f"  ! failed: {r.status_code} {r.text[:200]}")

        # ── Price Observations ───────────────────────────
        prices = [
            {"property_id": prop_ids[0], "price_per_m2": 6500000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2025-01-15"},
            {"property_id": prop_ids[0], "price_per_m2": 6750000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2025-06-01"},
            {"property_id": prop_ids[0], "price_per_m2": 7000000,  "currency": "COP", "property_type": "vivienda",  "source": "web_scrape", "observed_date": "2026-01-10"},
            {"property_id": prop_ids[1], "price_per_m2": 3200000,  "currency": "COP", "property_type": "lote",      "source": "manual",     "observed_date": "2025-03-20"},
            {"property_id": prop_ids[1], "price_per_m2": 3500000,  "currency": "COP", "property_type": "lote",      "source": "manual",     "observed_date": "2026-02-15"},
            {"property_id": prop_ids[2], "price_per_m2": 4200000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2025-02-01"},
            {"property_id": prop_ids[2], "price_per_m2": 4500000,  "currency": "COP", "property_type": "vivienda",  "source": "web_scrape", "observed_date": "2025-09-15"},
            {"property_id": prop_ids[3], "price_per_m2": 5800000,  "currency": "COP", "property_type": "comercial", "source": "manual",     "observed_date": "2025-05-10"},
            {"property_id": prop_ids[3], "price_per_m2": 6100000,  "currency": "COP", "property_type": "comercial", "source": "manual",     "observed_date": "2026-01-20"},
            {"property_id": prop_ids[4], "price_per_m2": 4000000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2024-06-01"},
            {"property_id": prop_ids[4], "price_per_m2": 4300000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2025-01-15"},
            {"property_id": prop_ids[4], "price_per_m2": 4800000,  "currency": "COP", "property_type": "vivienda",  "source": "web_scrape", "observed_date": "2026-01-05"},
            {"property_id": prop_ids[5], "price_per_m2": 3200000,  "currency": "COP", "property_type": "vivienda",  "source": "manual",     "observed_date": "2025-04-01"},
            {"property_id": prop_ids[5], "price_per_m2": 3500000,  "currency": "COP", "property_type": "vivienda",  "source": "web_scrape", "observed_date": "2025-11-01"},
            {"property_id": prop_ids[5], "price_per_m2": 3800000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2026-02-01"},
            {"property_id": prop_ids[6], "price_per_m2": 3000000,  "currency": "COP", "property_type": "oficina",   "source": "manual",     "observed_date": "2025-03-01"},
            {"property_id": prop_ids[6], "price_per_m2": 3200000,  "currency": "COP", "property_type": "oficina",   "source": "agent",      "observed_date": "2025-10-15"},
            {"property_id": prop_ids[6], "price_per_m2": 3500000,  "currency": "COP", "property_type": "oficina",   "source": "web_scrape", "observed_date": "2026-01-30"},
            {"property_id": prop_ids[7], "price_per_m2": 3800000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2025-07-01"},
            {"property_id": prop_ids[7], "price_per_m2": 4100000,  "currency": "COP", "property_type": "vivienda",  "source": "web_scrape", "observed_date": "2025-12-15"},
            {"property_id": prop_ids[7], "price_per_m2": 4400000,  "currency": "COP", "property_type": "vivienda",  "source": "agent",      "observed_date": "2026-03-01"},
        ]
        for p in prices:
            r = await c.post(f"/properties/{p['property_id']}/prices", json=p)
            if r.status_code == 201:
                print(f"  + price obs {p['price_per_m2']:,.0f} COP/m²")
            else:
                print(f"  ! price failed: {r.status_code} {r.text[:200]}")

        # ── Transactions ─────────────────────────────────
        txs = [
            {"property_id": prop_ids[4], "transaction_type": "venta", "transaction_date": "2025-06-15",
             "price_total": 273000000, "price_per_m2": 4200000, "currency": "COP", "area_m2": 65,
             "buyer_name": "María Fernanda López", "seller_name": "Inmobiliaria Verde", "broker_name": "Laura Mejía",
             "created_by": agent_id},
            {"property_id": prop_ids[0], "transaction_type": "venta", "transaction_date": "2025-09-20",
             "price_total": 573750000, "price_per_m2": 6750000, "currency": "COP", "area_m2": 85,
             "buyer_name": "Andrés Felipe Gómez", "seller_name": "Constructora Central", "broker_name": "Laura Mejía",
             "created_by": agent_id},
            {"property_id": prop_ids[2], "transaction_type": "venta", "transaction_date": "2026-01-10",
             "price_total": 324000000, "price_per_m2": 4500000, "currency": "COP", "area_m2": 72,
             "buyer_name": "Santiago Restrepo", "seller_name": "Proyectos del Valle",
             "created_by": agent_id},
        ]
        for t in txs:
            r = await c.post("/transactions/", json=t)
            if r.status_code == 201:
                print(f"  + transaction {t['transaction_type']}: {t['price_total']:,.0f} COP")
            else:
                print(f"  ! transaction failed: {r.status_code} {r.text[:200]}")

    print("\n✅ Seed complete!")


if __name__ == "__main__":
    asyncio.run(seed())
