from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    name: str
    geoapify: str
    osm_tag: str
    words: tuple[str, ...]

_ALL = (
    Category("pharmacy", "healthcare.pharmacy", "amenity=pharmacy",
             ("pharmacy", "pharmacies", "chemist", "medical store", "medicine", "dawai")),
    Category("dentist", "healthcare.dentist", "amenity=dentist",
             ("dentist", "dental", "tooth", "teeth")),
    Category("hospital", "healthcare.hospital", "amenity=hospital",
             ("hospital", "emergency")),
    Category("clinic", "healthcare.clinic_or_praxis", "amenity=clinic",
             ("clinic", "doctor")),
    Category("restaurant", "catering.restaurant", "amenity=restaurant",
             ("restaurant", "food", "biryani", "dinner", "lunch")),
    Category("cafe", "catering.cafe", "amenity=cafe",
             ("cafe", "coffee", "chai")),
    Category("supermarket", "commercial.supermarket", "shop=supermarket",
             ("supermarket", "grocery", "kirana")),
    Category("bank", "service.financial.bank", "amenity=bank",
             ("bank",)),
    Category("salon", "service.beauty.hairdresser", "shop=hairdresser",
             ("salon", "haircut", "barber")),
    Category("gym", "sport.fitness", "leisure=fitness_centre",
             ("gym", "fitness", "workout")),
    Category("hotel", "accommodation.hotel", "tourism=hotel",
             ("hotel",)),
    Category("car repair", "service.vehicle.repair", "shop=car_repair",
             ("mechanic", "car repair", "garage")),
)

CATEGORIES = {category.name: category for category in _ALL} 