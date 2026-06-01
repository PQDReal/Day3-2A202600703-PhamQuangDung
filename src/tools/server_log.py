from typing import List, Dict, Union

# Cơ sở dữ liệu giả lập về các chỗ ở đang cho thuê tại Việt Nam
MOCK_RENTALS = [
    {"id": 201, "name": "Old Quarter Riverside Boutique", "city": "Ha Noi", "price_per_night": 68.0, "rating": 4.4, "cleaning_fee": 15.0},
    {"id": 202, "name": "French Quarter Heritage Hotel", "city": "Ha Noi", "price_per_night": 92.0, "rating": 4.6, "cleaning_fee": 20.0},
    {"id": 203, "name": "West Lake Panorama Suites", "city": "Ha Noi", "price_per_night": 110.0, "rating": 4.8, "cleaning_fee": 25.0},
    {"id": 204, "name": "Tay Ho Lakeview Apartment", "city": "Ha Noi", "price_per_night": 75.0, "rating": 4.3, "cleaning_fee": 18.0},
    {"id": 205, "name": "Hoan Kiem Boutique Stay", "city": "Ha Noi", "price_per_night": 52.0, "rating": 4.1, "cleaning_fee": 12.0},
    {"id": 206, "name": "Ba Dinh Executive Rooms", "city": "Ha Noi", "price_per_night": 120.0, "rating": 4.9, "cleaning_fee": 30.0},
    {"id": 207, "name": "Hanoi Central Luxury Flat", "city": "Ha Noi", "price_per_night": 160.0, "rating": 4.7, "cleaning_fee": 35.0},
    {"id": 208, "name": "Truc Bach Garden Retreat", "city": "Ha Noi", "price_per_night": 98.0, "rating": 4.5, "cleaning_fee": 22.0},
    {"id": 209, "name": "Dong Da Modern Studio", "city": "Ha Noi", "price_per_night": 60.0, "rating": 4.2, "cleaning_fee": 14.0},
    {"id": 210, "name": "Times City Family Residence", "city": "Ha Noi", "price_per_night": 82.0, "rating": 4.4, "cleaning_fee": 20.0},
    {"id": 211, "name": "Hanoi Old Town Capsule", "city": "Ha Noi", "price_per_night": 45.0, "rating": 4.0, "cleaning_fee": 10.0},
    {"id": 212, "name": "City Center Business Suite", "city": "Ha Noi", "price_per_night": 140.0, "rating": 4.8, "cleaning_fee": 28.0},
    {"id": 213, "name": "Ngoc Khanh Sky View Apartment", "city": "Ha Noi", "price_per_night": 105.0, "rating": 4.6, "cleaning_fee": 24.0},
    {"id": 214, "name": "Cau Giay Tech Loft", "city": "Ha Noi", "price_per_night": 70.0, "rating": 4.1, "cleaning_fee": 18.0},
    {"id": 215, "name": "Lotte Center Premium Room", "city": "Ha Noi", "price_per_night": 175.0, "rating": 4.9, "cleaning_fee": 32.0},
    {"id": 216, "name": "Vincom Plaza Residence", "city": "Ha Noi", "price_per_night": 125.0, "rating": 4.7, "cleaning_fee": 27.0},
    {"id": 217, "name": "Truong Chinh Budget Guesthouse", "city": "Ha Noi", "price_per_night": 42.0, "rating": 3.9, "cleaning_fee": 9.0},
    {"id": 218, "name": "Nhat Tan Riverside Loft", "city": "Ha Noi", "price_per_night": 118.0, "rating": 4.6, "cleaning_fee": 26.0},
    {"id": 219, "name": "Phu Doan Peaceful Stay", "city": "Ha Noi", "price_per_night": 65.0, "rating": 4.2, "cleaning_fee": 16.0},
    {"id": 220, "name": "Thanh Xuan Comfort Rooms", "city": "Ha Noi", "price_per_night": 58.0, "rating": 4.1, "cleaning_fee": 15.0},
    {"id": 221, "name": "VinHome Green Bay Retreat", "city": "Ha Noi", "price_per_night": 130.0, "rating": 4.8, "cleaning_fee": 29.0},
    {"id": 222, "name": "Hanoi Opera House Loft", "city": "Ha Noi", "price_per_night": 145.0, "rating": 4.9, "cleaning_fee": 31.0},
    {"id": 223, "name": "Chocolate Hotel Boutique", "city": "Ha Noi", "price_per_night": 99.0, "rating": 4.5, "cleaning_fee": 23.0},
    {"id": 224, "name": "West Lake Quiet Villa", "city": "Ha Noi", "price_per_night": 135.0, "rating": 4.8, "cleaning_fee": 30.0},
    {"id": 225, "name": "Golden Lotus Circle Hotel", "city": "Ho Chi Minh", "price_per_night": 118.0, "rating": 4.6, "cleaning_fee": 26.0},
    {"id": 226, "name": "Saigon Riverside Penthouse", "city": "Ho Chi Minh", "price_per_night": 156.0, "rating": 4.9, "cleaning_fee": 33.0},
    {"id": 227, "name": "Ben Thanh Central Rooms", "city": "Ho Chi Minh", "price_per_night": 89.0, "rating": 4.5, "cleaning_fee": 20.0},
    {"id": 228, "name": "District 1 Loft & Lounge", "city": "Ho Chi Minh", "price_per_night": 132.0, "rating": 4.8, "cleaning_fee": 29.0},
    {"id": 229, "name": "Thao Dien Garden Suites", "city": "Ho Chi Minh", "price_per_night": 103.0, "rating": 4.6, "cleaning_fee": 24.0},
    {"id": 230, "name": "Pham Ngu Lao Budget Stay", "city": "Ho Chi Minh", "price_per_night": 47.0, "rating": 4.1, "cleaning_fee": 13.0},
    {"id": 231, "name": "Saigon Opera View Apartment", "city": "Ho Chi Minh", "price_per_night": 139.0, "rating": 4.7, "cleaning_fee": 30.0},
    {"id": 232, "name": "District 3 Heritage Flat", "city": "Ho Chi Minh", "price_per_night": 96.0, "rating": 4.5, "cleaning_fee": 22.0},
    {"id": 233, "name": "Nguyen Hue Premium Studio", "city": "Ho Chi Minh", "price_per_night": 147.0, "rating": 4.9, "cleaning_fee": 31.0},
    {"id": 234, "name": "Can Tho Riverfront Rooms", "city": "Ho Chi Minh", "price_per_night": 57.0, "rating": 4.2, "cleaning_fee": 14.0},
    {"id": 235, "name": "Saigon Sky Garden Stay", "city": "Ho Chi Minh", "price_per_night": 123.0, "rating": 4.7, "cleaning_fee": 27.0},
    {"id": 236, "name": "My Khe Beachfront Studio", "city": "Da Nang", "price_per_night": 110.0, "rating": 4.6, "cleaning_fee": 24.0},
    {"id": 237, "name": "Han River View Apartment", "city": "Da Nang", "price_per_night": 95.0, "rating": 4.5, "cleaning_fee": 20.0},
    {"id": 238, "name": "Marble Mountain Retreat", "city": "Da Nang", "price_per_night": 83.0, "rating": 4.4, "cleaning_fee": 18.0},
    {"id": 239, "name": "Dragon Bridge Luxury Room", "city": "Da Nang", "price_per_night": 142.0, "rating": 4.9, "cleaning_fee": 31.0},
    {"id": 240, "name": "Non Nuoc Art Villa", "city": "Da Nang", "price_per_night": 128.0, "rating": 4.7, "cleaning_fee": 27.0},
    {"id": 241, "name": "An Thuong Beach Guesthouse", "city": "Da Nang", "price_per_night": 68.0, "rating": 4.3, "cleaning_fee": 15.0},
    {"id": 242, "name": "Lotte Mart City Loft", "city": "Da Nang", "price_per_night": 102.0, "rating": 4.6, "cleaning_fee": 23.0},
    {"id": 243, "name": "Sandy Bay Peaceful Stay", "city": "Da Nang", "price_per_night": 78.0, "rating": 4.2, "cleaning_fee": 17.0},
    {"id": 244, "name": "Nha Trang Seaside Suite", "city": "Nha Trang", "price_per_night": 90.0, "rating": 4.5, "cleaning_fee": 22.0},
    {"id": 245, "name": "Vinpearl Island Retreat", "city": "Nha Trang", "price_per_night": 175.0, "rating": 4.9, "cleaning_fee": 32.0},
    {"id": 246, "name": "Beachfront Family Apartment", "city": "Nha Trang", "price_per_night": 78.0, "rating": 4.3, "cleaning_fee": 18.0},
    {"id": 247, "name": "City Center Night Market Stay", "city": "Nha Trang", "price_per_night": 65.0, "rating": 4.1, "cleaning_fee": 16.0},
    {"id": 248, "name": "Ancient Town Riverside Homestay", "city": "Hoi An", "price_per_night": 72.0, "rating": 4.5, "cleaning_fee": 18.0},
    {"id": 249, "name": "Old Quarter Lantern House", "city": "Hoi An", "price_per_night": 85.0, "rating": 4.7, "cleaning_fee": 21.0},
    {"id": 250, "name": "An Bang Beach Relax Stay", "city": "Hoi An", "price_per_night": 88.0, "rating": 4.6, "cleaning_fee": 22.0},
    {"id": 251, "name": "Da Lat Flower Valley Villa", "city": "Da Lat", "price_per_night": 82.0, "rating": 4.5, "cleaning_fee": 19.0},
    {"id": 252, "name": "Pine Forest Cozy Cottage", "city": "Da Lat", "price_per_night": 74.0, "rating": 4.4, "cleaning_fee": 17.0},
    {"id": 253, "name": "Valley of Love Suite", "city": "Da Lat", "price_per_night": 98.0, "rating": 4.7, "cleaning_fee": 23.0},
    {"id": 254, "name": "Imperial Citadel Riverside Stay", "city": "Hue", "price_per_night": 70.0, "rating": 4.4, "cleaning_fee": 18.0},
    {"id": 255, "name": "Perfume River Boutique Hotel", "city": "Hue", "price_per_night": 95.0, "rating": 4.6, "cleaning_fee": 21.0},
    {"id": 256, "name": "Ancient Capital Garden Rooms", "city": "Hue", "price_per_night": 62.0, "rating": 4.3, "cleaning_fee": 16.0},
    {"id": 257, "name": "Halong Bay View Terrace", "city": "Ha Long", "price_per_night": 120.0, "rating": 4.7, "cleaning_fee": 26.0},
    {"id": 258, "name": "Island Breeze Hotel", "city": "Ha Long", "price_per_night": 99.0, "rating": 4.5, "cleaning_fee": 22.0},
]

CITY_MAP = {
    "ha noi": "ha noi",
    "hanoi": "ha noi",
    "hà nội": "ha noi",
    "ha-noi": "ha noi",
    "ho chi minh": "ho chi minh",
    "hochiminh": "ho chi minh",
    "hcmc": "ho chi minh",
    "saigon": "ho chi minh",
    "saigon": "ho chi minh",
    "da nang": "da nang",
    "danang": "da nang",
    "nha trang": "nha trang",
    "nhatrang": "nha trang",
    "hoi an": "hoi an",
    "hoian": "hoi an",
    "da lat": "da lat",
    "dalat": "da lat",
    "hue": "hue",
    "ha long": "ha long",
    "halong": "ha long",
    "quang ninh": "ha long",
}


def _normalize_city(city: str) -> str:
    normalized = city.strip().lower()
    return CITY_MAP.get(normalized, normalized)


def search_rentals(city: str, max_price: float, min_rating: float) -> Union[List[Dict], str]:
    """Lọc các chỗ ở tại các thành phố hỗ trợ ở Việt Nam theo giá tối đa mỗi đêm và đánh giá tối thiểu."""
    target_city = _normalize_city(city)
    supported_cities = {"ha noi", "ho chi minh", "da nang", "nha trang", "hoi an", "da lat", "hue", "ha long"}

    if target_city not in supported_cities:
        return (
            "Chỉ hỗ trợ đề xuất khách sạn tại Việt Nam. "
            "Vui lòng nhập một trong các thành phố sau: Ha Noi, Ho Chi Minh, Da Nang, Nha Trang, Hoi An, Da Lat, Hue, Ha Long."
        )

    filtered = [
        prop for prop in MOCK_RENTALS
        if _normalize_city(prop["city"]) == target_city
        and prop["price_per_night"] <= float(max_price)
        and prop["rating"] >= float(min_rating)
    ]

    if not filtered:
        return f"Không tìm thấy chỗ ở nào khớp với tiêu chí tại {city} dưới {max_price}/đêm với đánh giá tối thiểu {min_rating}."
    return filtered


def calculate_stay_cost(price_per_night: float, nights: int, cleaning_fee: float, tax_rate: float) -> str:
    """Tính toán tổng chi phí lưu trú bao gồm phí cố định và phần trăm thuế."""
    try:
        base_stay = float(price_per_night) * int(nights)
        subtotal = base_stay + float(cleaning_fee)
        total_cost = subtotal * (1.0 + float(tax_rate))
        return f"Total Cost: {round(total_cost, 2)} EUR (Base: {base_stay} EUR, Cleaning: {cleaning_fee} EUR, Tax: {tax_rate * 100}%)"
    except (ValueError, TypeError):
        return "Lỗi: Đầu vào không phải là số hợp lệ để tính chi phí."

# --- Cấu trúc Công cụ (Tool Schemas) cho phi-3-mini ---

search_rentals_tool = {
    "name": "search_rentals",
    "description": (
        "Queries available hotel rentals across Vietnam. "
        "USE THIS TOOL to find properties in supported Vietnamese cities by budget and rating. "
        "It does not support locations outside Vietnam."
    ),
    "parameters": {
        "city": "The target city name as a string. Supported cities: Ha Noi, Ho Chi Minh, Da Nang, Nha Trang, Hoi An, Da Lat, Hue, Ha Long.",
        "max_price": "The maximum allowed nightly rate as a float number.",
        "min_rating": "The minimum acceptable star rating as a float out of 5.0."
    },
    "function": search_rentals
}

calculate_stay_tool = {
    "name": "calculate_stay_cost",
    "description": (
        "Computes the final invoice amount for a rental booking. "
        "USE THIS TOOL exclusively to process booking subtotals, cleaning fees, and local taxes. "
        "DO NOT attempt to multiply or add these values manually inside the thoughts."
    ),
    "parameters": {
        "price_per_night": "The nightly baseline price of the selected property as a float.",
        "nights": "The total integer number of nights planned for the stay.",
        "cleaning_fee": "The one-time flat cleaning fee from the property details as a float.",
        "tax_rate": "The local city tourism tax expressed as a decimal float (e.g., 0.05 for a 5% tax)."
    },
    "function": calculate_stay_cost
}
