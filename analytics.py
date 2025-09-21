from typing import Any, Dict, List


def calculate_zone_distribution(time_in_zones: List[int]) -> Dict[str, Any]:
    total_time = sum(time_in_zones)
    if total_time == 0:
        return {"zones": [], "percentages": [], "total_time": 0}

    percentages = [(zone_time / total_time) * 100 for zone_time in time_in_zones]

    zone_labels = ["Z1", "Z2", "Z3", "Z4", "Z5", "Z6", "Z7"]
    zones = []

    for i, (time, pct) in enumerate(zip(time_in_zones, percentages)):
        if i < len(zone_labels):
            zones.append({
                "zone": zone_labels[i],
                "time_seconds": time,
                "percentage": round(pct, 1)
            })

    return {
        "zones": zones,
        "total_time": total_time
    }


def calculate_combined_zones(time_in_zones: List[int]) -> Dict[str, Any]:
    if len(time_in_zones) < 7:
        return {"error": "Insufficient zone data"}

    zone1_2 = time_in_zones[0] + time_in_zones[1]  # Easy/Aerobic
    zone3 = time_in_zones[2]  # Tempo
    zone4_5_6_7 = sum(time_in_zones[3:7])  # Threshold/VO2/Neuromuscular

    total_time = sum(time_in_zones)
    if total_time == 0:
        return {"zones": [], "total_time": 0}

    combined = [
        {"zone": "Easy (Z1-Z2)", "time_seconds": zone1_2, "percentage": round((zone1_2 / total_time) * 100, 1)},
        {"zone": "Tempo (Z3)", "time_seconds": zone3, "percentage": round((zone3 / total_time) * 100, 1)},
        {"zone": "Hard (Z4-Z7)", "time_seconds": zone4_5_6_7, "percentage": round((zone4_5_6_7 / total_time) * 100, 1)}
    ]

    return {
        "zones": combined,
        "total_time": total_time
    }


def classify_training_distribution(combined_zones: Dict[str, Any]) -> str:
    if "zones" not in combined_zones or len(combined_zones["zones"]) < 3:
        return "unknown"

    easy_pct = combined_zones["zones"][0]["percentage"]
    tempo_pct = combined_zones["zones"][1]["percentage"]
    hard_pct = combined_zones["zones"][2]["percentage"]

    # Polarized: >75% easy, <10% tempo, >15% hard
    if easy_pct > 75 and tempo_pct < 10 and hard_pct > 15:
        return "polarized"

    # Pyramidal: High easy, moderate tempo, low hard (decreasing pattern)
    if easy_pct > 60 and tempo_pct > hard_pct and tempo_pct > 10:
        return "pyramidal"

    # Threshold: High tempo zone focus
    if tempo_pct > 25:
        return "threshold"

    # HIT (High Intensity Training): High hard zone focus
    if hard_pct > 25:
        return "hit"

    # Base: Very high easy zone
    if easy_pct > 85:
        return "base"

    return "mixed"


def calculate_training_stats(summary_data: Dict[str, Any]) -> Dict[str, Any]:
    stats = {
        "total_distance": 0,
        "total_duration": 0,
        "total_climbing": 0,
        "total_load": 0,
        "total_kcal": 0,
        "total_kj": 0,
        "tss_load": 0,
        "coasting_time": 0,
        "activity_count": 0
    }

    # Extract from summary data based on Intervals.icu API structure
    if isinstance(summary_data, list):
        for item in summary_data:
            if isinstance(item, dict):
                stats["total_distance"] += item.get("distance", 0)
                stats["total_duration"] += item.get("movingTime", 0)
                stats["total_climbing"] += item.get("totalElevationGain", 0)
                stats["total_load"] += item.get("load", 0)
                stats["total_kcal"] += item.get("calories", 0)
                stats["total_kj"] += item.get("kj", 0)
                stats["tss_load"] += item.get("tss", 0)
                stats["coasting_time"] += item.get("coastingTime", 0)
                stats["activity_count"] += 1

    # Convert to readable units
    stats["total_distance_km"] = round(stats["total_distance"] / 1000, 1) if stats["total_distance"] else 0
    stats["total_duration_hours"] = round(stats["total_duration"] / 3600, 1) if stats["total_duration"] else 0
    stats["total_climbing_m"] = stats["total_climbing"]

    return stats


def analyze_totals(summary_data: Dict[str, Any]) -> Dict[str, Any]:
    analysis = {
        "training_stats": calculate_training_stats(summary_data),
        "power_zones": {},
        "hr_zones": {},
        "combined_zones": {},
        "training_classification": "unknown"
    }

    # Extract zone data if available
    time_in_power_zones = summary_data.get("timeInZones", [])
    time_in_hr_zones = summary_data.get("timeInHrZones", [])

    if time_in_power_zones:
        analysis["power_zones"] = calculate_zone_distribution(time_in_power_zones)
        analysis["combined_zones"] = calculate_combined_zones(time_in_power_zones)
        analysis["training_classification"] = classify_training_distribution(analysis["combined_zones"])

    if time_in_hr_zones:
        analysis["hr_zones"] = calculate_zone_distribution(time_in_hr_zones)

    return analysis