"""CLEARPATH CDP — Currency & Exchange Rate Utils."""
import random


class NDPBMFetcher:
    """Fetches Nilai Dasar Penghitungan Bea Masuk (NDPBM)."""

    def get_rate(self, currency_code: str) -> float:
        """
        Mock implementation. In production, this would fetch from
        Bank Indonesia or DJBC API for current exchange rates.
        """
        rates = {
            "USD": 15500.0,
            "EUR": 16800.0,
            "JPY": 105.0,
            "CNY": 2150.0,
            "SGD": 11500.0,
            "IDR": 1.0,
        }
        
        # Add slight variance to mock real-time rates
        base_rate = rates.get(currency_code.upper(), 15000.0)
        variance = base_rate * 0.01  # +/- 1%
        
        return round(base_rate + random.uniform(-variance, variance), 2)
