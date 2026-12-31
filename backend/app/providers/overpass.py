from app.core.config import settings
from app.core.errors import SourceUnavailable
from app.core.geo import distance_m
from app.core.http_client import request_json
from app.schemas.place import Place

MAX_ELEMENTS = 300
PHONE_TAGS = ("phone", "contact:phone", "contact:mobile", "phone_no")
ADDRESS_TAGS = ("addr:housenumber", "addr:street", "addr:suburb", "addr:city")


async def find_places(
    category: str, osm_tag: str, lat: float, lon: float, radius_m: int
) -> list[Place]:
    query = (
        f"[out:json][timeout:10];"
        f"nwr[{osm_tag}][name](around:{radius_m},{lat},{lon});"
        f"out center {MAX_ELEMENTS};"
    )
    data = await request_json("POST", settings.overpass_url, data={"data": query})
    if "remark" in data:
        raise SourceUnavailable(f"Overpass: {data['remark']}")
    return [_to_place(element, category, lat, lon) for element in data["elements"]]


def _to_place(element: dict, category: str, lat: float, lon: float) -> Place:
    tags = element["tags"]
    point = element.get("center", element)
    address = ", ".join(tags[tag] for tag in ADDRESS_TAGS if tag in tags)
    return Place(
        id=f"{element['type']}/{element['id']}",
        name=tags["name"],
        category=category,
        lat=point["lat"],
        lon=point["lon"],
        distance_m=distance_m(lat, lon, point["lat"], point["lon"]),
        phone=next((tags[tag] for tag in PHONE_TAGS if tag in tags), None),
        opening_hours=tags.get("opening_hours"),
        address=address or None,
    )