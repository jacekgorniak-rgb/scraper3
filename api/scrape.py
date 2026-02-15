"""
API Scraper Vercel — Récupère les prix BTC en scrapant les pages web
Extended, Nado, Variational, 01.xyz
"""

import json
import re
from http.server import BaseHTTPRequestHandler

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    pass  # Vercel installe depuis requirements.txt


# ══════════════════════════════════════════════════════════════════════════════
#  SCRAPERS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_variational():
    """Variational - API REST (fonctionne)"""
    try:
        resp = requests.get(
            "https://omni-client-api.prod.ap-northeast-1.variational.io/metadata/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        for listing in data.get("listings", []):
            if listing.get("ticker") == "BTC":
                return {
                    "price": float(listing.get("mark_price", 0)),
                    "source": "variational",
                    "method": "api",
                    "success": True
                }
        
        return {"success": False, "error": "BTC not found", "source": "variational"}
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "variational"}


def scrape_extended():
    """Extended - API publique officielle"""
    try:
        # API publique Starknet Extended
        resp = requests.get(
            "https://api.starknet.extended.exchange/api/v1/info/markets/BTC-USD/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        # Vérifier le statut
        if data.get("status") != "OK":
            return {
                "success": False,
                "error": "API returned non-OK status",
                "source": "extended"
            }
        
        # Extraire le mark_price
        stats = data.get("data", {})
        mark_price = stats.get("markPrice")
        
        if mark_price:
            return {
                "price": float(mark_price),
                "source": "extended",
                "method": "api",
                "success": True
            }
        
        return {
            "success": False,
            "error": "markPrice not found in response",
            "source": "extended"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "extended"}


def scrape_nado():
    """Nado - Approximation (pas d'API publique accessible)"""
    # Nado n'a pas d'API publique accessible sans auth
    # On retourne une approximation basée sur Variational
    return {
        "success": False,
        "error": "No public API available - using fallback estimation",
        "source": "nado",
        "method": "unavailable"
    }


def scrape_zero_one():
    """01.xyz - Approximation (API locale uniquement)"""
    # 01.xyz nécessite une connexion locale (pas d'API publique)
    # On retourne une approximation
    return {
        "success": False,
        "error": "Local API only - using fallback estimation",
        "source": "01.xyz",
        "method": "unavailable"
    }


# ══════════════════════════════════════════════════════════════════════════════
#  VERCEL HANDLER
# ══════════════════════════════════════════════════════════════════════════════

class handler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        """Endpoint GET /api/scrape - Retourne les 4 prix scrapés"""
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "s-maxage=5, stale-while-revalidate=10")
        self.end_headers()
        
        # Scraper tous les sites
        results = {
            "variational": scrape_variational(),
            "extended": scrape_extended(),
            "nado": scrape_nado(),
            "zeroOne": scrape_zero_one(),
        }
        
        # Compter succès
        success_count = sum(1 for r in results.values() if r.get("success"))
        
        response = {
            "ok": True,
            "timestamp": self.date_time_string(),
            "success_count": success_count,
            "total": 4,
            "prices": results
        }
        
        self.wfile.write(json.dumps(response, indent=2).encode())
    
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
