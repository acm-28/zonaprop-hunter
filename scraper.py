"""
Módulo de Scraping para Zonaprop Argentina.
Descarga y procesa páginas de listados de propiedades en venta en CABA publicadas HOY.
"""

import time
import random
import re
import json
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 Edg/123.0.0.0",
]

TARGET_BARRIO_SLUGS = [
    "recoleta", "palermo", "belgrano", "caballito", "colegiales",
    "villa-crespo", "almagro", "chacarita", "villa-urquiza", "nunez",
    "coghlan", "saavedra", "villa-ortuzar", "retiro",
    "parque-patricios", "parque-chacabuco", "pompeya"
]

def extract_days_ago_from_text(pub_text: str) -> int:
    if not pub_text:
        return 0
    t = pub_text.lower().strip()
    if "hoy" in t or "hora" in t or "minuto" in t or "segundo" in t:
        return 0
    if "ayer" in t:
        return 1
    m = re.search(r'(\d+)\s+d[ií]a', t)
    if m:
        return int(m.group(1))
    m = re.search(r'(\d+)\s+semana', t)
    if m:
        return int(m.group(1)) * 7
    m = re.search(r'(\d+)\s+mes', t)
    if m:
        return int(m.group(1)) * 30
    if "a\u00f1o" in t or "ano" in t:
        m = re.search(r'(\d+)\s+a[ñn]o', t)
        return (int(m.group(1)) if m else 1) * 365
    return 0

class ZonapropScraper:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.search_cfg = config.get("search", {})
        self.session = requests.Session()

    def _get_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "es-419,es;q=0.9,en;q=0.8",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Ch-Ua": '"Chromium";v="124", "Google Chrome";v="124"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
        }

    def build_url(self, location: str = "capital-federal", page: int = 1, antiquity_slug: Optional[str] = None) -> str:
        """Construye la URL con filtros optimizados para Zonaprop."""
        prop_type = self.search_cfg.get("property_type", "departamentos-ph")
        max_price = self.search_cfg.get("max_price_usd", 125000)
        min_m2 = self.search_cfg.get("min_m2", 50)
        sort_by = self.search_cfg.get("sort_by", "orden-publicado-descendente")

        loc_slug = location.strip().lower().replace(" ", "-")
        slug_parts = [prop_type, "venta", loc_slug]

        if min_m2 and min_m2 > 0:
            slug_parts.append(f"mas-{min_m2}-m2")

        if antiquity_slug:
            slug_parts.append(antiquity_slug)

        if max_price and max_price > 0:
            slug_parts.append(f"menos-{max_price}-dolar")

        if sort_by:
            slug_parts.append(sort_by)

        if page > 1:
            slug_parts.append(f"pagina-{page}")

        url = f"https://www.zonaprop.com.ar/{'-'.join(slug_parts)}.html"
        return url

    def _extract_preloaded_data(self, html: str) -> tuple[set, Dict[str, Optional[int]]]:
        """
        Extrae desde window.__PRELOADED_STATE__ -> listStore.listPostings:
        1) El conjunto de postingIds que REALMENTE coinciden con los filtros de la búsqueda
           (excluyendo cards de 'propiedades similares / recomendaciones' que Zonaprop inyecta al pie).
        2) Un mapa {postingId: antiguedad_anios} desde mainFeatures.CFT5.value.
        """
        valid_ids = set()
        ages_map: Dict[str, Optional[int]] = {}
        try:
            m = re.search(r'window\.__PRELOADED_STATE__\s*=\s*(\{.*)', html, re.DOTALL)
            if not m:
                return valid_ids, ages_map
            data, _ = json.JSONDecoder().raw_decode(m.group(1))
            postings = data.get("listStore", {}).get("listPostings", [])
            for p in postings:
                pid = str(p.get("postingId", ""))
                if not pid:
                    continue
                valid_ids.add(pid)
                cft5 = (p.get("mainFeatures") or {}).get("CFT5") or {}
                val = cft5.get("value")
                if val is not None:
                    s_val = str(val).strip().lower()
                    if "estrenar" in s_val:
                        ages_map[pid] = 0
                    else:
                        digits = re.search(r'(\d+)', s_val)
                        if digits:
                            ages_map[pid] = int(digits.group(1))
        except Exception:
            pass
        return valid_ids, ages_map

    def fetch_page(self, url: str) -> Optional[str]:
        """Realiza la petición HTTP con reintentos y delay de cortesía."""
        headers = self._get_headers()
        for attempt in range(1, 4):
            try:
                time.sleep(random.uniform(1.2, 2.2))
                response = self.session.get(url, headers=headers, timeout=15)
                if response.status_code == 200:
                    return response.text
                elif response.status_code == 404:
                    return None
            except Exception as e:
                time.sleep(attempt * 2)
        return None

    def fetch_property_details(self, url: str) -> Dict[str, Optional[int]]:
        """
        Consulta la ficha individual de la propiedad en Zonaprop y extrae:
        - user_views: cantidad real de personas que vieron el aviso (últimos 30 días)
        - building_age_years: antigüedad real declarada en la ficha (0 = A estrenar, N = N años)
        """
        result: Dict[str, Optional[int]] = {"user_views": None, "building_age_years": None}
        html = self.fetch_page(url)
        if not html:
            return result

        v_match = re.search(r'usersViews\s*=\s*(\d+)', html)
        if v_match:
            try:
                result["user_views"] = int(v_match.group(1))
            except ValueError:
                pass

        # Extraer antigüedad desde icon-antiguedad en la ficha
        soup = BeautifulSoup(html, "html.parser")
        ant_icon = soup.select_one('[class*="icon-antiguedad"]')
        if ant_icon and ant_icon.parent:
            ant_txt = re.sub(r'\s+', ' ', ant_icon.parent.get_text(" ", strip=True)).lower()
            if "estrenar" in ant_txt:
                result["building_age_years"] = 0
            elif "construcci" in ant_txt:
                result["building_age_years"] = -1
            else:
                num_m = re.search(r'(\d+)', ant_txt)
                if num_m:
                    result["building_age_years"] = int(num_m.group(1))

        return result

    def fetch_property_views(self, url: str) -> Optional[int]:
        """Wrapper compatible para obtener únicamente usersViews."""
        return self.fetch_property_details(url).get("user_views")

    def parse_card(self, card) -> Optional[Dict[str, Any]]:
        """Extrae de forma precisa todos los campos de una tarjeta de propiedad."""
        try:
            posting_id = card.get("data-id")
            if not posting_id:
                return None

            raw_link = card.get("data-to-posting", "")
            if not raw_link:
                a_tag = card.find("a", href=True)
                if a_tag:
                    raw_link = a_tag["href"]

            if not raw_link:
                return None

            clean_path = raw_link.split("?")[0]
            link = f"https://www.zonaprop.com.ar{clean_path}" if clean_path.startswith("/") else clean_path
            is_development = "emprendimiento" in link.lower()

            # 1. Antigüedad / Fecha de publicación
            antiquity_el = (
                card.select_one('[class*="posting-antiquity-date"], [class*="antiquity"], [class*="publication-date"]')
                or card.find(attrs={"data-qa": lambda x: x and ("antiquity" in x.lower() or "date" in x.lower())})
            )
            antiquity_text = antiquity_el.get_text(strip=True) if antiquity_el else ""

            if not antiquity_text:
                for div in card.find_all(['div', 'span']):
                    t = div.get_text(strip=True)
                    if t and any(w in t.lower() for w in ['publicado hoy', 'publicado ayer', 'hace ', 'publicado hace']):
                        antiquity_text = t
                        break

            # 2. Precio
            price_el = (
                card.find(attrs={"data-qa": lambda x: x and "price" in x.lower()})
                or card.select_one('[class*="price-value"], [class*="PriceValue"], [class*="price"], [class*="Price"]')
            )
            price_raw = price_el.get_text(strip=True) if price_el else ""

            currency = "USD"
            if "ARS" in price_raw or ("$" in price_raw and "USD" not in price_raw and "U$S" not in price_raw):
                currency = "ARS"

            price_val = None
            nums = re.findall(r'[\d\.]+', price_raw)
            if nums:
                clean_p = nums[-1].replace('.', '')
                try:
                    price_val = int(clean_p)
                except ValueError:
                    pass

            # 3. Expensas
            expenses_el = (
                card.find(attrs={"data-qa": lambda x: x and "expensas" in x.lower()})
                or card.select_one('[class*="expenses"], [class*="Expenses"]')
            )
            expenses_raw = expenses_el.get_text(strip=True) if expenses_el else ""
            expenses_val = None
            if expenses_raw:
                exp_nums = re.findall(r'[\d\.]+', expenses_raw)
                if exp_nums:
                    try:
                        expenses_val = int(exp_nums[-1].replace('.', ''))
                    except ValueError:
                        pass

            # 4. Vistas / Visualizaciones (si está presente en la tarjeta)
            views_el = card.select_one('[class*="views"], [class*="visitas"], [class*="visualizaciones"]')
            views_raw = views_el.get_text(strip=True) if views_el else ""
            user_views = None
            if views_raw:
                v_nums = re.findall(r'[\d\.]+', views_raw)
                if v_nums:
                    try:
                        user_views = int(v_nums[-1].replace('.', ''))
                    except ValueError:
                        pass

            # 5. Características principales (m2, amb, dorm, baños, coch)
            features_el = (
                card.find(attrs={"data-qa": lambda x: x and "feature" in x.lower()})
                or card.select_one('[class*="mainFeatures"], [class*="Features"], [class*="postingMainFeatures"]')
            )
            features_raw = features_el.get_text(separator=" | ", strip=True) if features_el else ""

            m2_tot = None
            m2_match = re.search(r'(\d+)\s*m[²2]\s*tot', features_raw, re.IGNORECASE) or re.search(r'(\d+)\s*m[²2]', features_raw, re.IGNORECASE)
            if m2_match:
                m2_tot = int(m2_match.group(1))

            m2_cub = None
            cub_match = re.search(r'(\d+)\s*m[²2]\s*cub', features_raw, re.IGNORECASE)
            if cub_match:
                m2_cub = int(cub_match.group(1))

            ambientes = None
            amb_match = re.search(r'(\d+)\s*amb', features_raw, re.IGNORECASE)
            if amb_match:
                ambientes = int(amb_match.group(1))

            dormitorios = None
            dorm_match = re.search(r'(\d+)\s*dorm', features_raw, re.IGNORECASE)
            if dorm_match:
                dormitorios = int(dorm_match.group(1))

            banos = None
            ban_match = re.search(r'(\d+)\s*bañ', features_raw, re.IGNORECASE)
            if ban_match:
                banos = int(ban_match.group(1))

            cocheras = None
            coch_match = re.search(r'(\d+)\s*coch', features_raw, re.IGNORECASE)
            if coch_match:
                cocheras = int(coch_match.group(1))

            # 5. Ubicación y Barrio
            loc_el = (
                card.find(attrs={"data-qa": lambda x: x and "location" in x.lower()})
                or card.select_one('[class*="location-text"], [class*="location"], [class*="Location"], [class*="postingLocation"]')
            )
            location_raw = loc_el.get_text(separator=" - ", strip=True) if loc_el else "Capital Federal"

            # 6. Dirección
            addr_el = card.select_one('[class*="location-address"], [class*="postingAddress"], [class*="Address"]')
            address = addr_el.get_text(strip=True) if addr_el else ""

            # 7. Imagen de Portada
            img_el = card.select_one('img')
            img_src = ""
            if img_el:
                img_src = img_el.get('src') or img_el.get('data-src') or img_el.get('data-lazy') or ""
                if img_el.get('srcset'):
                    parts = img_el['srcset'].split(',')
                    if parts:
                        img_src = parts[-1].strip().split(' ')[0]

            # 8. Título / Descripción del aviso
            title_el = (
                card.find(attrs={"data-qa": lambda x: x and "description" in x.lower()})
                or card.select_one('[class*="posting-description"], [class*="postingTitle"], [class*="Title"], h2, h3')
            )
            title = title_el.get_text(strip=True) if title_el else ""
            if not title:
                title = f"Departamento {ambientes or ''} amb en {location_raw}".strip()

            return {
                "id": f"ZPROP-{posting_id}",
                "title": title,
                "description": title,
                "source": "Zonaprop",
                "source_badge": "🔵 Zonaprop",
                "publication_date_text": antiquity_text or "Publicado hoy",
                "is_new": True,
                "price_raw": price_raw,
                "price_val": price_val,
                "currency": currency,
                "expenses_raw": expenses_raw,
                "expenses_val": expenses_val,
                "user_views": user_views,
                "features_raw": features_raw,
                "m2_tot": m2_tot,
                "m2_cub": m2_cub,
                "ambientes": ambientes,
                "dormitorios": dormitorios,
                "banos": banos,
                "cocheras": cocheras,
                "location": location_raw,
                "address": address,
                "image": img_src,
                "link": link,
                "is_development": is_development,
            }
        except Exception:
            return None

    def scrape(
        self,
        max_pages: Optional[int] = None,
        locations: Optional[List[str]] = None,
        max_days_ago: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Ejecuta el rastreo de Zonaprop.
        Soporta rastreo de avisos de HOY o de un rango de días (max_days_ago)
        a través de una lista de zonas/barrios o en CABA general,
        aplicando filtros nativos de superficie y antigüedad del edificio.
        """
        pages = max_pages or self.search_cfg.get("pages_to_scrape", 5)
        only_today = self.search_cfg.get("only_published_today", True) if max_days_ago is None else False
        max_antiquity = self.search_cfg.get("max_antiquity_years")

        if max_antiquity is not None:
            if max_antiquity <= 0:
                antiquity_slugs = ["a-estrenar"]
            elif max_antiquity <= 5:
                antiquity_slugs = ["hasta-5-anos", "a-estrenar"]
            elif max_antiquity <= 10:
                antiquity_slugs = ["hasta-10-anos", "a-estrenar"]
            elif max_antiquity <= 20:
                antiquity_slugs = ["hasta-20-anos", "a-estrenar"]
            else:
                antiquity_slugs = [None]
        else:
            antiquity_slugs = [None]

        target_locations = locations or [self.search_cfg.get("location", "capital-federal")]
        all_raw_properties = []
        seen_ids = set()

        mode_desc = f"≤ {max_days_ago} días" if max_days_ago is not None else ("Publicados HOY" if only_today else "Todos los recientes")
        ant_desc = f" | Antigüedad ≤ {max_antiquity} años" if max_antiquity is not None else ""
        print(f"\n[Scraper Zonaprop] Iniciando rastreo ({mode_desc}{ant_desc}) en {len(target_locations)} zona(s)...")

        for loc_idx, location in enumerate(target_locations, 1):
            print(f"\n  📍 Explorando zona [{loc_idx}/{len(target_locations)}]: {location.upper()}")
            for ant_slug in antiquity_slugs:
                ant_label = ant_slug or "todas-antiguedades"
                for page in range(1, pages + 1):
                    url = self.build_url(location=location, page=page, antiquity_slug=ant_slug)
                    html = self.fetch_page(url)
                    if not html:
                        break

                    valid_ids, ages_map = self._extract_preloaded_data(html)
                    soup = BeautifulSoup(html, "html.parser")
                    cards = soup.select('div[data-id][data-to-posting]')

                    if not cards:
                        cards = soup.find_all(attrs={"data-qa": lambda x: x and "posting" in x.lower()})

                    if not cards or not valid_ids:
                        break

                    page_count = 0
                    new_valid_seen = 0
                    reached_older_ads = False

                    for card in cards:
                        prop = self.parse_card(card)
                        if not prop:
                            continue

                        raw_pid = prop["id"].replace("ZPROP-", "")
                        # Ignorar tarjetas de 'propiedades similares / recomendaciones' que Zonaprop inyecta fuera del filtro
                        if raw_pid not in valid_ids:
                            continue

                        if prop["id"] in seen_ids:
                            continue

                        seen_ids.add(prop["id"])
                        new_valid_seen += 1

                        # Asignar antigüedad real del edificio
                        building_age = ages_map.get(raw_pid)
                        if building_age is None and ant_slug == "a-estrenar":
                            building_age = 0
                        prop["building_age_years"] = building_age
                        if building_age == 0:
                            prop["building_age_text"] = "A estrenar"
                        elif building_age == 1:
                            prop["building_age_text"] = "1 año"
                        elif building_age is not None:
                            prop["building_age_text"] = f"{building_age} años"
                        else:
                            prop["building_age_text"] = None

                        pub_text = prop.get("publication_date_text", "").lower()
                        days_ago = extract_days_ago_from_text(pub_text)
                        is_today = "hoy" in pub_text or "hora" in pub_text or "minuto" in pub_text or "segundo" in pub_text

                        # Filtro de fecha
                        if max_days_ago is not None:
                            if days_ago > max_days_ago:
                                reached_older_ads = True
                                continue
                        elif only_today and not is_today:
                            reached_older_ads = True
                            continue

                        all_raw_properties.append(prop)
                        page_count += 1

                    print(f"      [Zonaprop | {ant_label}] Página {page}: {len(valid_ids)} filtrados ({page_count} válidos en fecha)")

                    if new_valid_seen == 0 or (reached_older_ads and page_count == 0) or len(valid_ids) < 30:
                        break

        print(f"\n[Scraper Zonaprop] Finalizado. Total de avisos recolectados: {len(all_raw_properties)}")
        return all_raw_properties
