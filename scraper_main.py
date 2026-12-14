"""
Zonaprop Hunter CABA - Script Principal
Rastreador, Evaluador y Monitor de Market Intelligence Inmobiliario en Capital Federal.
Mantiene un histórico activo de oportunidades de los últimos 10 días.
"""

import os
import sys

# Configurar encoding UTF-8 en stdout/stderr para compatibilidad con terminales Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import json
import shutil
import argparse
import webbrowser
from datetime import datetime

from scraper import ZonapropScraper, TARGET_BARRIO_SLUGS
from evaluator import evaluate_and_rank_properties, NEIGHBORHOOD_DEMAND_VIEWS
from storage import merge_and_sync_history, record_daily_market_snapshot, load_history
from market_analytics import compute_market_analytics
from html_generator import generate_html_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
DEFAULT_OUTPUT_HTML = os.path.join(BASE_DIR, "output", "zonaprop_oportunidades.html")
ROOT_INDEX_HTML = os.path.join(BASE_DIR, "index.html")

class DualLogger:
    def __init__(self, filepath, orig_stream, append=False):
        self.orig_stream = orig_stream
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        mode = "a" if append else "w"
        self.file = open(filepath, mode, encoding="utf-8", errors="replace")

    def write(self, data):
        self.orig_stream.write(data)
        self.file.write(data)
        self.file.flush()

    def flush(self):
        self.orig_stream.flush()
        self.file.flush()

def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def main():
    log_dir = os.path.join(BASE_DIR, "logs")
    last_log = os.path.join(log_dir, "task_last_run.log")
    try:
        sys.stdout = DualLogger(last_log, sys.stdout)
        sys.stderr = DualLogger(last_log, sys.stderr, append=True)
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Zonaprop Hunter - Oportunidades & Market Intelligence CABA")
    parser.add_argument("--max-price", type=int, help="Precio maximo en USD (ej: 75000)")
    parser.add_argument("--min-price", type=int, help="Precio minimo en USD (ej: 20000)")
    parser.add_argument("--pages", type=int, help="Cantidad de paginas de Zonaprop a consultar (ej: 5)")
    parser.add_argument("--barrios", type=str, help="Barrios separados por coma (ej: palermo,recoleta,caballito)")
    parser.add_argument("--max-usd-m2", type=int, help="Tope maximo de USD por m2 (ej: 1900)")
    parser.add_argument("--retention-days", type=int, help="Cantidad de dias de historico a retener en cartera (ej: 10)")
    parser.add_argument("--all-dates", action="store_true", help="Desactivar filtro estricto de hoy y traer todos los recientes")
    parser.add_argument("--sort", type=str, choices=["orden-publicado-descendente", "orden-precio-menor"], help="Criterio de ordenamiento en Zonaprop")
    parser.add_argument("--no-browser", action="store_true", help="No abrir automaticamente el navegador al finalizar")
    parser.add_argument("--output", type=str, help="Ruta de guardado del archivo HTML de reporte")
    parser.add_argument("--since", type=str, help="Fecha minima de publicacion YYYY-MM-DD (ej: 2026-09-28)")
    parser.add_argument("--scan-barrios", action="store_true", help="Escanear individualmente cada uno de los barrios objetivo")
    
    args = parser.parse_args()

    config = load_config()
    search_cfg = config.setdefault("search", {})

    # Sobrescribir configuracion con argumentos CLI si fueron provistos
    if args.max_price:
        search_cfg["max_price_usd"] = args.max_price
    if args.min_price:
        search_cfg["min_price_usd"] = args.min_price
    if args.pages:
        search_cfg["pages_to_scrape"] = args.pages
    if args.max_usd_m2:
        search_cfg["max_usd_m2"] = args.max_usd_m2
    if args.all_dates:
        search_cfg["only_published_today"] = False
    if args.retention_days:
        search_cfg["history_retention_days"] = args.retention_days
    if args.sort:
        search_cfg["sort_by"] = args.sort
    if args.barrios:
        search_cfg["filter_barrios"] = [b.strip() for b in args.barrios.split(",") if b.strip()]

    max_days_ago = None
    if args.since:
        try:
            target_dt = datetime.strptime(args.since, "%Y-%m-%d")
            diff = (datetime.now() - target_dt).days
            max_days_ago = max(0, diff)
            search_cfg["only_published_today"] = False
            search_cfg["history_retention_days"] = max(search_cfg.get("history_retention_days", 10), max_days_ago + 3)
        except Exception as e:
            print(f"[Aviso] Formato de fecha invalido para --since: {e}")

    # Determinar si se escanea por barrios objetivo o general
    if args.scan_barrios or args.since:
        target_locations = TARGET_BARRIO_SLUGS + ["capital-federal"]
    elif search_cfg.get("filter_barrios"):
        target_locations = [b.lower().replace(" ", "-") for b in search_cfg["filter_barrios"]]
    else:
        target_locations = [search_cfg.get("location", "capital-federal")]

    only_today = search_cfg.get("only_published_today", True) if max_days_ago is None else False
    retention_days = search_cfg.get("history_retention_days", 14)
    output_file = args.output or DEFAULT_OUTPUT_HTML

    print("=" * 68)
    print(" [ZONAPROP HUNTER & MARKET INTELLIGENCE CABA]")
    print(f" Fecha y Hora:        {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f" Filtro Precio Max:   USD {search_cfg.get('max_price_usd', 125000):,}")
    print(f" Superficie Minima:   {search_cfg.get('min_m2', 50)} m²")
    print(f" Antiguedad Maxima:   {search_cfg.get('max_antiquity_years', 10)} años")
    print(f" Tope USD/m2:         USD {search_cfg.get('max_usd_m2', 2500):,}")
    if max_days_ago is not None:
        print(f" Rango de Fecha:      Desde {args.since} (≤ {max_days_ago} días)")
    else:
        print(f" Modo Publicados Hoy: {' ACTIVADO (Solo avisos de hoy)' if only_today else ' Todos los recientes'}")
    print(f" Histórico en cartera:{retention_days} días de retención continua")
    print(f" Zonas a explorar:    {len(target_locations)} zona(s)")
    print("=" * 68)

    # 1. Scrapear propiedades de Zonaprop
    scraper = ZonapropScraper(config)
    raw_properties = scraper.scrape(
        max_pages=search_cfg.get("pages_to_scrape", 5),
        locations=target_locations,
        max_days_ago=max_days_ago
    )

    if not raw_properties:
        print("\n[Aviso] No se encontraron avisos nuevos en Zonaprop en esta corrida.")
        # Aun asi, si hay histórico previo de los últimos 10 días, cargarlo para no dejar la web vacía
        processed_properties, new_count = merge_and_sync_history([], retention_days=retention_days)
    else:
        # 2. Evaluar y rankear oportunidades (filtro anti-pozos activo)
        print("\n[Evaluador] Analizando y calculando scores de oportunidad en Zonaprop...")
        ranked_properties = evaluate_and_rank_properties(raw_properties, config)

        # 2.1 Enriquecer con vistas REALES y verificar antigüedad real en cada ficha de Zonaprop
        if ranked_properties:
            history_data = load_history()
            existing_deals = history_data.get("active_deals", {})
            max_antiquity_limit = search_cfg.get("max_antiquity_years", 10)
            verified_properties = []
            print(f"[Scraper Zonaprop] Extrayendo vistas reales y verificando antigüedad para {len(ranked_properties)} oportunidades calificadas...")
            for p in ranked_properties:
                prop_id = str(p.get("id"))
                if prop_id in existing_deals and existing_deals[prop_id].get("user_views", 0) > 0 and existing_deals[prop_id].get("building_age_years") is not None:
                    cached_age = existing_deals[prop_id].get("building_age_years")
                    if max_antiquity_limit is not None and (cached_age < 0 or cached_age > max_antiquity_limit):
                        continue
                    p["user_views"] = existing_deals[prop_id]["user_views"]
                    p["user_views_formatted"] = existing_deals[prop_id].get("user_views_formatted", f"{p['user_views']:,}".replace(",", "."))
                    verified_properties.append(p)
                    continue
                link = p.get("link")
                if link:
                    details = scraper.fetch_property_details(link)
                    real_views = details.get("user_views")
                    detail_age = details.get("building_age_years")
                    # Doble validación estricta de antigüedad desde la ficha individual
                    if detail_age is not None:
                        if max_antiquity_limit is not None and (detail_age < 0 or detail_age > max_antiquity_limit):
                            continue
                        p["building_age_years"] = detail_age
                        p["building_age_formatted"] = "A estrenar" if detail_age == 0 else ("1 año" if detail_age == 1 else f"{detail_age} años")
                    if real_views is not None and real_views > 0:
                        p["user_views"] = real_views
                        p["user_views_formatted"] = f"{real_views:,}".replace(",", ".")
                    elif not p.get("user_views") or p["user_views"] == 0:
                        fb_views = NEIGHBORHOOD_DEMAND_VIEWS.get(p.get("barrio"), 32)
                        p["user_views"] = fb_views
                        p["user_views_formatted"] = f"{fb_views:,}".replace(",", ".")
                verified_properties.append(p)
            ranked_properties = verified_properties

        # 3. Procesar y sincronizar con el histórico de los últimos 10 días
        print(f"[Historial] Sincronizando cartera acumulada de los últimos {retention_days} días...")
        processed_properties, new_count = merge_and_sync_history(ranked_properties, retention_days=retention_days)

    # 4. Calcular Inteligencia de Mercado y Métricas Avanzadas
    print("[Market Intelligence] Generando mapas de calor, matrices y radar de insights...")
    history_data = load_history()
    past_snapshots = history_data.get("daily_snapshots", [])
    
    analytics = compute_market_analytics(processed_properties, config, historical_snapshots=past_snapshots)
    
    # Registrar snapshot diario en el acumulador histórico
    record_daily_market_snapshot(analytics.get("macro", {}))

    # 5. Generar Reporte HTML (en output/ y en index.html para Vercel)
    print(f"[Reporte] Generando dashboard interactivo en: {output_file}")
    generated_path = generate_html_report(processed_properties, analytics, output_file)
    
    try:
        shutil.copyfile(output_file, ROOT_INDEX_HTML)
        print(f"[Vercel] Actualizado index.html en la raíz del proyecto.")
    except Exception as e:
        print(f"[Aviso] No se pudo copiar a index.html: {e}")

    # 6. Resumen de resultados en consola
    macro = analytics.get("macro", {})
    print("\n" + "=" * 68)
    print(f" 📊 RESUMEN EJECUTIVO (CARTERA ACTIVA {retention_days} DÍAS)")
    print("=" * 68)
    print(f" ✅ Total avisos rastreados en esta corrida: {len(raw_properties)}")
    print(f" ✨ Nuevas oportunidades detectadas hoy:     {new_count}")
    print(f" 💎 Total oportunidades activas en cartera: {len(processed_properties)}")
    print(f" 📐 Valor medio metro cuadrado:             USD {macro.get('avg_usd_m2', 0):,}/m²")
    print(f" 🏷️ Descuento medio vs barrio:              {macro.get('avg_discount_pct', 0)}%")
    print(f" 🚪 Mediana de precio en oferta:            USD {macro.get('median_price', 0):,}")

    if processed_properties:
        top_deal = processed_properties[0]
        days_ago = top_deal.get("days_ago", 0)
        age_str = "Hoy" if days_ago == 0 else f"Hace {days_ago} días"
        print(f"\n 🔥 TOP OPORTUNIDAD EN CARTERA:")
        print(f"    - Barrio:      {top_deal['barrio']} ({top_deal.get('address', 'Sin calle')})")
        print(f"    - Precio:      {top_deal['price_usd_formatted']} ({top_deal['usd_m2_formatted']})")
        print(f"    - Detección:   {top_deal.get('first_seen_date', 'Hoy')} ({age_str})")
        print(f"    - Descuento:   {top_deal['discount_pct']}% vs promedio del barrio")
        print(f"    - Link:        {top_deal['link']}")

    insights = analytics.get("insights", [])
    if insights:
        print(f"\n 🎯 INSIGHTS DEL RADAR:")
        for ins in insights[:3]:
            print(f"    • {ins['title']}: {ins['desc']}")

    print("\n[OK] Dashboard y reporte HTML generado exitosamente.")
    
    # 7. Abrir en navegador
    if not args.no_browser:
        abs_path = os.path.abspath(generated_path)
        print(f"[Navegador] Abriendo {abs_path}...")
        webbrowser.open(f"file:///{abs_path.replace(os.sep, '/')}")

if __name__ == "__main__":
    main()
