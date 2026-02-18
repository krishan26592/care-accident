import requests
import logging

logger = logging.getLogger(__name__)

class LocationFetcher:
    """
    Fetches current location using IP-based geolocation API.
    """

    def get_location(self):
        """
        Fetches latitude, longitude, and address.
        Returns a dict with 'lat', 'lon', 'address'.
        """
        try:
            response = requests.get('http://ipapi.co/json/')
            data = response.json()
            lat = data.get('latitude')
            lon = data.get('longitude')
            address = data.get('city', 'Unknown') + ', ' + data.get('country_name', 'Unknown')
            if lat and lon:
                logger.info(f"Location fetched: {lat}, {lon}")
                return {'lat': lat, 'lon': lon, 'address': address}
            else:
                logger.error("Failed to fetch location")
                return {'lat': None, 'lon': None, 'address': 'Unknown'}
        except Exception as e:
            logger.error(f"Error fetching location: {e}")
            return {'lat': None, 'lon': None, 'address': 'Unknown'}