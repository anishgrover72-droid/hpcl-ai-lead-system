# app/product_demand_forecast/
# Product-first discovery: Where will demand rise for X product?

from app.product_demand_forecast.forecaster import (
    forecast_by_product,
    forecast_by_region,
)

__all__ = ["forecast_by_product", "forecast_by_region"]
