from fastapi import APIRouter, HTTPException, Query
import httpx

router = APIRouter(prefix="/stores", tags=["stores"])

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


@router.get("/nearby")
async def nearby_stores(postcode: str = Query(..., description="Indian postcode e.g. 560001")) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "MenuKart/1.0 (menukart-production.up.railway.app)"}) as client:
            geo = await client.get(NOMINATIM_URL, params={
                "q": f"{postcode}, India",
                "format": "json",
                "limit": 1,
            })
            geo.raise_for_status()
            geo_results = geo.json()
            if not geo_results:
                raise HTTPException(404, "Postcode not found")

            lat = float(geo_results[0]["lat"])
            lng = float(geo_results[0]["lon"])

            query = f"""
[out:json][timeout:15];
(
  node["shop"~"supermarket|grocery|convenience"](around:5000,{lat},{lng});
  way["shop"~"supermarket|grocery|convenience"](around:5000,{lat},{lng});
);
out body center 15;
"""
            places = await client.post(OVERPASS_URL, content=query)
            places.raise_for_status()
            elements = places.json().get("elements", [])
    except HTTPException:
        raise
    except Exception:
        return []

    stores = []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        # Get coordinates (node has lat/lon directly; way has center)
        if el["type"] == "node":
            elat, elng = el["lat"], el["lon"]
        else:
            center = el.get("center", {})
            elat, elng = center.get("lat", lat), center.get("lon", lng)

        stores.append({
            "name": name,
            "address": ", ".join(filter(None, [
                tags.get("addr:housenumber"),
                tags.get("addr:street"),
                tags.get("addr:suburb"),
                tags.get("addr:city"),
            ])) or tags.get("addr:full", ""),
            "maps_url": f"https://www.openstreetmap.org/?mlat={elat}&mlon={elng}&zoom=17",
        })

    return stores
