"""CLEARPATH CDP — HS Code Validation Utils."""
import re


class HSCodeValidator:
    """Validates and formats Harmonized System (HS) Codes."""

    @staticmethod
    def format_hs_code(raw_code: str) -> str:
        """
        Format HS Code to standard 8 or 10 digit BTKI format.
        Removes non-numeric chars and ensures correct length.
        """
        # Extract only digits
        digits_only = re.sub(r"\D", "", raw_code)
        
        # Pad to 8 digits minimum
        if len(digits_only) < 8:
            digits_only = digits_only.ljust(8, "0")
            
        # Truncate to 10 digits max
        if len(digits_only) > 10:
            digits_only = digits_only[:10]
            
        return digits_only

    @staticmethod
    def is_valid(raw_code: str) -> bool:
        """Check if HS Code appears structurally valid."""
        digits = re.sub(r"\D", "", raw_code)
        return len(digits) in (8, 10)
