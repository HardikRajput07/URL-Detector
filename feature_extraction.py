import ipaddress
import socket
from urllib.parse import urlparse

import requests


def _is_public_host(hostname):
    """Allow only hostnames that resolve exclusively to public IP addresses."""
    try:
        addresses = socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
        if not addresses:
            return False

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])
            if not ip.is_global:
                return False
        return True
    except (OSError, ValueError):
        return False


def extract_features(url):
    features = {}

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please enter a valid URL.")

    url = url.strip()
    if len(url) > 2048:
        raise ValueError("URL must be 2048 characters or fewer.")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Enter a valid URL beginning with http:// or https://.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing embedded usernames or passwords are not accepted.")

    features["url_length"] = len(url)
    features["at_symbol"] = url.count("@")
    features["nb_dots"] = url.count(".")
    features["nb_hyphens"] = url.count("-")
    features["nb_and"] = url.lower().count("and")
    features["nb_or"] = url.lower().count("or")
    features["nb_www"] = url.lower().count("www")
    features["nb_com"] = url.lower().count("com")
    features["nb_underscore"] = url.count("_")

    sensitive_words = [
        "confirm", "account", "secure", "webscr",
        "banking", "login", "signin"
    ]
    features["sensitive_words_count"] = sum(
        url.lower().count(word) for word in sensitive_words
    )

    features["path_length"] = len(parsed.path)
    features["isHttps"] = 1 if parsed.scheme == "https" else 0

    # Avoid making requests to localhost, private networks, or redirect targets.
    if _is_public_host(parsed.hostname):
        try:
            response = requests.get(
                url,
                timeout=(2, 3),
                allow_redirects=False,
                stream=True,
                headers={"User-Agent": "URL-Detector/1.0"},
            )
            features["valid_url"] = 1 if response.status_code == 200 else 0
            response.close()
        except requests.exceptions.RequestException:
            features["valid_url"] = 0
    else:
        features["valid_url"] = 0

    return features


if __name__ == "__main__":
    print(extract_features("https://example.com"))
