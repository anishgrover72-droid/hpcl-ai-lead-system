# app/routing.py
# ==========================================================
# Layer 8: Lead Routing & Territory Mapping
# Match company location → DSRO → nearest depot
# ==========================================================

from typing import Optional

# Location → DS Regional Office
LOCATION_TO_DSRO = {
    "mumbai": "DSRO_Mumbai",
    "pune": "DSRO_Pune",
    "delhi": "DSRO_Delhi",
    "ncr": "DSRO_Delhi",
    "gurgaon": "DSRO_Delhi",
    "noida": "DSRO_Delhi",
    "bangalore": "DSRO_Bangalore",
    "bengaluru": "DSRO_Bangalore",
    "chennai": "DSRO_Chennai",
    "kolkata": "DSRO_Kolkata",
    "hyderabad": "DSRO_Hyderabad",
    "ahmedabad": "DSRO_Ahmedabad",
    "default": "DSRO_Central",
}

# DSRO → nearest HPCL depot (for HPCL-native explainability)
DSRO_TO_DEPOT = {
    "DSRO_Mumbai": "Mumbai Depot",
    "DSRO_Pune": "Pune Depot",
    "DSRO_Delhi": "Tikri Kalan Depot",
    "DSRO_Bangalore": "Bangalore Depot",
    "DSRO_Chennai": "Chennai Depot",
    "DSRO_Kolkata": "Kolkata Depot",
    "DSRO_Hyderabad": "Hyderabad Depot",
    "DSRO_Ahmedabad": "Ahmedabad Depot",
    "DSRO_Central": "Nearest regional depot",
}


def route_lead(
    company_name: str,
    locations: Optional[list] = None,
    industry: Optional[str] = None,
) -> tuple[str, Optional[str]]:
    """
    Route lead to DSRO and (optionally) officer.
    Returns (dsro_id, officer_id).
    officer_id is None if load-balancing not configured.
    """
    loc_list = locations or []
    search = " ".join([company_name.lower()] + [str(l).lower() for l in loc_list])

    for keyword, dsro in LOCATION_TO_DSRO.items():
        if keyword in search:
            return dsro, None

    return LOCATION_TO_DSRO["default"], None


def get_nearest_depot(dsro: str) -> str:
    """HPCL depot nearest to DSRO territory."""
    return DSRO_TO_DEPOT.get(dsro, "Nearest regional depot")
