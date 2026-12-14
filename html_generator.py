"""
Generador de Dashboard HTML interactivo para Oportunidades Inmobiliarias y Market Intelligence en CABA.
Incluye Plano 2D Arquitectónico Artesanal con límites de desplazamiento, centrado interactivo en barrios al clic,
comparador directo entre barrios (VS ligero de baja carga cognitiva y desplegable), distribución de precios limpia sin lista redundante,
catálogo completo de los 48 barrios de CABA, ordenamiento alfabético por defecto y tooltips conceptuales (ℹ️).
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Zonaprop Hunter CABA | Cartera & Market Intelligence</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-primary: #0b1120;
            --bg-secondary: #131c31;
            --bg-card: #17233d;
            --bg-card-hover: #1e2f52;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --accent-primary: #38bdf8;
            --accent-green: #10b981;
            --accent-emerald: #059669;
            --accent-flame: #f97316;
            --accent-purple: #a855f7;
            --accent-indigo: #6366f1;
            --accent-yellow: #eab308;
            --border-color: #243454;
            --radius-md: 12px;
            --radius-lg: 16px;
            --shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
        }

        body {
            background-color: var(--bg-primary);
            color: var(--text-primary);
            padding: 24px 20px;
            min-height: 100vh;
        }

        .container {
            max-width: 1440px;
            margin: 0 auto;
        }

        /* HEADER */
        header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            margin-bottom: 24px;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--border-color);
        }

        .brand-title {
            font-size: 26px;
            font-weight: 800;
            display: flex;
            align-items: center;
            gap: 10px;
            background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-badge {
            font-size: 12px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            -webkit-text-fill-color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.3);
        }

        .header-meta {
            color: var(--text-secondary);
            font-size: 13px;
        }

        /* TOP NAV TABS */
        .nav-tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 26px;
            background: var(--bg-secondary);
            padding: 6px;
            border-radius: var(--radius-md);
            border: 1px solid var(--border-color);
            width: fit-content;
        }

        .nav-tab {
            background: transparent;
            border: none;
            color: var(--text-secondary);
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .nav-tab.active {
            background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%);
            color: #fff;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3);
        }

        .nav-tab:hover:not(.active) {
            color: var(--text-primary);
            background: rgba(255, 255, 255, 0.05);
        }

        /* KPI CARDS */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 16px;
            margin-bottom: 26px;
        }

        .kpi-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            padding: 18px 20px;
            position: relative;
            overflow: hidden;
        }

        .kpi-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-primary);
        }

        .kpi-card.flame::before { background: var(--accent-flame); }
        .kpi-card.green::before { background: var(--accent-green); }
        .kpi-card.purple::before { background: var(--accent-purple); }
        .kpi-card.indigo::before { background: var(--accent-indigo); }

        .kpi-label {
            font-size: 12px;
            color: var(--text-secondary);
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
            display: flex;
            align-items: center;
        }

        .kpi-value {
            font-size: 26px;
            font-weight: 800;
            color: var(--text-primary);
        }

        .kpi-sub {
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 4px;
        }

        /* INFO TOOLTIPS */
        .info-tip {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 15px;
            height: 15px;
            border-radius: 50%;
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            font-size: 10px;
            font-weight: 800;
            cursor: help;
            position: relative;
            margin-left: 6px;
            vertical-align: middle;
            user-select: none;
            transition: all 0.2s;
        }

        .info-tip:hover {
            background: #38bdf8;
            color: #0f172a;
        }

        .info-tip .info-tip-text {
            visibility: hidden;
            opacity: 0;
            width: 230px;
            background: #0f172a;
            color: #f8fafc;
            text-align: left;
            border-radius: 8px;
            padding: 8px 11px;
            position: absolute;
            z-index: 9999;
            bottom: 140%;
            left: 50%;
            transform: translateX(-50%);
            font-size: 11px;
            font-weight: 500;
            line-height: 1.4;
            border: 1px solid #38bdf8;
            box-shadow: 0 10px 25px rgba(0,0,0,0.6);
            transition: opacity 0.2s;
            pointer-events: none;
            white-space: normal;
            text-transform: none;
        }

        .info-tip:hover .info-tip-text {
            visibility: visible;
            opacity: 1;
        }

        /* FILTERS TOOLBAR */
        .toolbar {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 20px;
            margin-bottom: 28px;
            box-shadow: var(--shadow);
        }

        .filters-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
            gap: 14px;
            align-items: end;
        }

        .filter-group {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .filter-group label {
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
        }

        .input-control, select.input-control {
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 9px 12px;
            border-radius: 8px;
            font-size: 13px;
            outline: none;
            transition: border-color 0.2s;
        }

        .input-control:focus {
            border-color: var(--accent-primary);
        }

        .toggles-row {
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            margin-top: 16px;
            padding-top: 14px;
            border-top: 1px solid var(--border-color);
            align-items: center;
            justify-content: space-between;
        }

        .checkbox-label {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            cursor: pointer;
            user-select: none;
        }

        .checkbox-label input {
            cursor: pointer;
            accent-color: var(--accent-primary);
            width: 16px;
            height: 16px;
        }

        .action-buttons {
            display: flex;
            gap: 10px;
            align-items: center;
        }

        .btn {
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 8px 14px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            text-decoration: none;
        }

        .btn:hover {
            background: var(--border-color);
        }

        .btn.active {
            background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%);
            border-color: #38bdf8;
            color: #fff;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.4);
        }

        .btn-primary {
            background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%);
            border: none;
            color: #fff;
        }

        .btn-primary:hover {
            opacity: 0.9;
            transform: translateY(-1px);
        }

        /* VIEW CONTROLS */
        .view-controls {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
        }

        .results-count {
            font-size: 15px;
            font-weight: 600;
            color: var(--text-secondary);
        }

        .view-toggle {
            display: flex;
            background: #0f172a;
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 2px;
        }

        .view-btn {
            background: transparent;
            border: none;
            color: var(--text-secondary);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 13px;
            cursor: pointer;
            font-weight: 600;
        }

        .view-btn.active {
            background: var(--bg-secondary);
            color: var(--text-primary);
        }

        /* GRID CARDS */
        .property-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
            gap: 20px;
        }

        .property-card {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
            position: relative;
        }

        .property-card:hover {
            transform: translateY(-3px);
            border-color: #475569;
            box-shadow: var(--shadow);
        }

        .property-card.is-contacted {
            border-color: rgba(16, 185, 129, 0.4);
            background: linear-gradient(180deg, rgba(16, 185, 129, 0.04) 0%, var(--bg-card) 100%);
        }

        .card-img-wrapper {
            position: relative;
            height: 190px;
            background: #0f172a;
            overflow: hidden;
        }

        .card-img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.3s;
        }

        .property-card:hover .card-img {
            transform: scale(1.04);
        }

        .badge-container {
            position: absolute;
            top: 12px;
            left: 12px;
            display: flex;
            flex-direction: column;
            gap: 6px;
            z-index: 2;
        }

        .badge {
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 700;
            backdrop-filter: blur(8px);
            box-shadow: 0 2px 6px rgba(0,0,0,0.4);
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }

        .badge-super {
            background: rgba(249, 115, 22, 0.9);
            color: #fff;
        }

        .badge-great {
            background: rgba(16, 185, 129, 0.9);
            color: #fff;
        }

        .badge-good {
            background: rgba(56, 189, 248, 0.9);
            color: #0f172a;
        }

        .badge-new {
            background: rgba(168, 85, 247, 0.9);
            color: #fff;
        }

        .badge-date {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: #38bdf8;
        }

        .badge-contacted {
            background: rgba(16, 185, 129, 0.95);
            color: #fff;
            box-shadow: 0 2px 8px rgba(16, 185, 129, 0.4);
        }

        .score-pill {
            position: absolute;
            top: 12px;
            right: 12px;
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.15);
            color: #38bdf8;
            font-weight: 800;
            font-size: 13px;
            padding: 4px 8px;
            border-radius: 8px;
            z-index: 2;
        }

        .card-body {
            padding: 16px;
            display: flex;
            flex-direction: column;
            flex-grow: 1;
        }

        .card-price-row {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 4px;
        }

        .card-price {
            font-size: 22px;
            font-weight: 800;
            color: #fff;
        }

        .card-sqm-price {
            font-size: 14px;
            font-weight: 700;
            color: var(--accent-green);
        }

        .card-expenses {
            font-size: 12px;
            color: var(--text-muted);
            margin-bottom: 12px;
            min-height: 18px;
        }

        .card-features {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 14px;
        }

        .feature-chip {
            background: #0f172a;
            border: 1px solid var(--border-color);
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            color: var(--text-secondary);
        }

        .card-location {
            font-size: 13px;
            font-weight: 600;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 6px;
            margin-bottom: 4px;
        }

        .card-discount {
            font-size: 12px;
            color: var(--accent-flame);
            font-weight: 600;
            margin-bottom: 10px;
        }

        .card-views-row {
            font-size: 12px;
            color: var(--text-secondary);
            margin-bottom: 14px;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .card-actions {
            margin-top: auto;
            display: flex;
            gap: 8px;
            align-items: center;
        }

        .card-btn {
            flex-grow: 1;
            text-align: center;
            padding: 10px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 700;
            text-decoration: none;
            transition: all 0.2s;
        }

        .card-btn-view {
            background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%);
            color: #fff;
        }

        .card-btn-view:hover {
            opacity: 0.9;
        }

        .contact-btn {
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            padding: 10px 12px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 6px;
            transition: all 0.2s;
            white-space: nowrap;
        }

        .contact-btn:hover {
            background: var(--border-color);
            color: #fff;
        }

        .contact-btn.active {
            background: rgba(16, 185, 129, 0.15);
            border-color: var(--accent-green);
            color: var(--accent-green);
        }

        .fav-btn {
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            width: 40px;
            height: 38px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s;
            flex-shrink: 0;
        }

        .fav-btn.active {
            color: #eab308;
            border-color: #eab308;
        }

        /* ==================== RESPONSIVE TABLE VIEW ==================== */
        .table-view {
            display: none;
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
            box-shadow: var(--shadow);
            width: 100%;
            max-width: 100%;
            margin-bottom: 24px;
        }

        .table-view table {
            width: 100%;
            min-width: 940px;
            border-collapse: collapse;
            font-size: 13px;
            text-align: left;
        }

        th {
            background: #0f172a;
            padding: 10px 12px;
            color: var(--text-secondary);
            font-weight: 700;
            border-bottom: 1px solid var(--border-color);
            line-height: 1.3;
            vertical-align: bottom;
            white-space: nowrap;
            position: sticky;
            top: 0;
            z-index: 5;
        }

        th.sortable-th {
            cursor: pointer;
            user-select: none;
            transition: background 0.2s, color 0.2s;
        }

        th.sortable-th:hover {
            background: #1e293b;
            color: #fff;
        }

        th.sortable-th .sort-icon {
            display: inline-block;
            margin-left: 4px;
            font-size: 11px;
            color: var(--text-muted);
            transition: transform 0.2s, color 0.2s;
        }

        th.sortable-th.active-sort {
            color: var(--accent-primary);
            background: rgba(56, 189, 248, 0.08);
        }

        th.sortable-th.active-sort .sort-icon {
            color: var(--accent-primary);
            font-weight: 800;
        }

        td {
            padding: 11px 12px;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-primary);
            vertical-align: middle;
            white-space: nowrap;
        }

        tr:hover td {
            background: var(--bg-card-hover);
        }

        tr.is-contacted td {
            background: rgba(16, 185, 129, 0.05);
        }

        .table-thumb {
            width: 54px;
            height: 40px;
            object-fit: cover;
            border-radius: 6px;
        }

        /* ==================== ARTISANAL CABA 2D PLANO (WITH PAN & ZOOM) ==================== */
        .artisan-map-wrapper {
            background: linear-gradient(180deg, #090e1a 0%, #111a2e 100%);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 24px;
            margin-bottom: 32px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0,0,0,0.6);
        }

        .map-header-row {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 14px;
            margin-bottom: 16px;
            z-index: 10;
            position: relative;
        }

        .map-stage-viewport {
            width: 100%;
            height: 600px;
            position: relative;
            overflow: hidden;
            border-radius: 12px;
            background: radial-gradient(circle at 60% 30%, rgba(30, 41, 59, 0.35) 0%, rgba(11, 17, 32, 0.95) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: grab;
            user-select: none;
            touch-action: none;
        }

        .map-stage-viewport.is-dragging {
            cursor: grabbing;
        }

        .caba-svg-canvas {
            width: 100%;
            height: 100%;
            overflow: visible;
        }

        /* BARRIO PATHS & HOVER EFFECTS */
        .barrio-polygon-group {
            cursor: pointer;
        }

        .barrio-poly {
            transition: fill 0.25s ease, stroke 0.2s ease, stroke-width 0.2s ease, filter 0.2s ease;
            stroke-linejoin: round;
        }

        .barrio-polygon-group:hover .barrio-poly {
            stroke: #ffffff !important;
            stroke-width: 2.8px !important;
            filter: drop-shadow(0 0 14px rgba(255, 255, 255, 0.6)) brightness(1.25);
        }

        .barrio-svg-label {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 10px;
            font-weight: 700;
            fill: #94a3b8;
            pointer-events: none;
            text-anchor: middle;
            user-select: none;
            transition: fill 0.2s;
        }

        .barrio-polygon-group:hover .barrio-svg-label {
            fill: #ffffff;
            font-weight: 800;
        }

        /* ZOOM CONTROLS WIDGET */
        .map-zoom-controls {
            position: absolute;
            bottom: 16px;
            right: 16px;
            display: flex;
            align-items: center;
            gap: 6px;
            background: rgba(15, 23, 42, 0.90);
            backdrop-filter: blur(10px);
            border: 1px solid var(--border-color);
            padding: 6px 12px;
            border-radius: 10px;
            z-index: 100;
            box-shadow: 0 4px 15px rgba(0,0,0,0.5);
        }

        .zoom-btn {
            background: #1e293b;
            border: 1px solid var(--border-color);
            color: #fff;
            width: 30px;
            height: 30px;
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-size: 17px;
            font-weight: 700;
            transition: all 0.2s;
            user-select: none;
        }

        .zoom-btn:hover {
            background: var(--accent-primary);
            color: #0f172a;
            border-color: var(--accent-primary);
        }

        .reset-zoom-btn {
            font-size: 13px;
        }

        .map-instruction-pill {
            position: absolute;
            top: 16px;
            left: 16px;
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            color: var(--text-secondary);
            font-size: 11px;
            padding: 5px 10px;
            border-radius: 8px;
            pointer-events: none;
            display: flex;
            align-items: center;
            gap: 6px;
            z-index: 90;
        }

        /* FLOATING TOOLTIP */
        .artisan-tooltip {
            position: absolute;
            pointer-events: none;
            display: none;
            background: rgba(15, 23, 42, 0.96);
            backdrop-filter: blur(12px);
            border: 1px solid #38bdf8;
            border-radius: 12px;
            padding: 14px 16px;
            z-index: 1000;
            box-shadow: 0 15px 35px rgba(0,0,0,0.7), 0 0 15px rgba(56, 189, 248, 0.25);
            font-family: 'Plus Jakarta Sans', sans-serif;
            min-width: 220px;
            transition: opacity 0.15s ease;
        }

        /* COASTLINE WATERMARK */
        .rio-label {
            position: absolute;
            top: 20px;
            right: 25px;
            font-size: 13px;
            font-weight: 800;
            letter-spacing: 4px;
            color: rgba(56, 189, 248, 0.25);
            user-select: none;
            pointer-events: none;
            text-transform: uppercase;
        }

        /* ANALYTICS SECTION STYLES */
        .analytics-grid {
            display: grid;
            grid-template-columns: 1.8fr 1.2fr;
            gap: 20px;
            margin-bottom: 28px;
        }

        @media (max-width: 992px) {
            .analytics-grid {
                grid-template-columns: 1fr;
            }
        }

        .chart-box {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 20px;
            box-shadow: var(--shadow);
        }

        .chart-title {
            font-size: 16px;
            font-weight: 700;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: var(--text-primary);
        }

        .chart-container {
            position: relative;
            height: 280px;
            width: 100%;
        }

        /* INSIGHTS RADAR */
        .insights-list {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }

        .insight-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            padding: 18px 20px;
            position: relative;
            transition: transform 0.2s, border-color 0.2s;
        }

        .insight-card:hover {
            transform: translateY(-2px);
            border-color: #475569;
        }

        .insight-header {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 8px;
        }

        .insight-icon {
            font-size: 22px;
        }

        .insight-category {
            font-size: 11px;
            font-weight: 700;
            color: var(--accent-primary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .insight-title {
            font-size: 15px;
            font-weight: 700;
            color: var(--text-primary);
            margin-bottom: 6px;
        }

        .insight-desc {
            font-size: 13px;
            color: var(--text-secondary);
            line-height: 1.5;
        }

        /* TYPOLOGY CARDS */
        .typology-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }

        .typology-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            padding: 20px;
            position: relative;
        }

        .typology-title {
            font-size: 16px;
            font-weight: 700;
            color: var(--accent-primary);
            margin-bottom: 14px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .typology-stat-row {
            display: flex;
            justify-content: space-between;
            font-size: 13px;
            padding: 6px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }

        .typology-stat-row:last-child {
            border-bottom: none;
        }

        .typology-stat-label {
            color: var(--text-secondary);
            display: flex;
            align-items: center;
        }

        .typology-stat-val {
            font-weight: 700;
            color: var(--text-primary);
        }

        /* HEATMAP TABLE */
        .heatmap-bar-container {
            width: 100%;
            height: 8px;
            background: #0f172a;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 4px;
        }

        .heatmap-bar {
            height: 100%;
            border-radius: 4px;
        }

        /* EMPTY STATE */
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: var(--text-secondary);
        }

        .empty-icon {
            font-size: 48px;
            margin-bottom: 12px;
        }

        /* FOOTER */
        footer {
            margin-top: 48px;
            text-align: center;
            font-size: 13px;
            color: var(--text-muted);
            border-top: 1px solid var(--border-color);
            padding-top: 24px;
        }

        /* RESPONSIVE MEDIA QUERIES */
        @media (max-width: 768px) {
            body {
                padding: 16px 12px;
            }
            .brand-title {
                font-size: 21px;
            }
            .artisan-map-wrapper {
                padding: 16px 12px;
            }
            .map-stage-viewport {
                height: 450px;
            }
            .kpi-grid {
                grid-template-columns: 1fr 1fr;
                gap: 10px;
            }
            .kpi-card {
                padding: 14px;
            }
            .kpi-value {
                font-size: 20px;
            }
            .nav-tabs {
                width: 100%;
                overflow-x: auto;
            }
            .nav-tab {
                flex: 1;
                justify-content: center;
                font-size: 13px;
                padding: 8px 12px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <div class="brand-title">
                    <span>🏢 Zonaprop Hunter CABA</span>
                    <span class="brand-badge">Deptos & PHs ≥ 50 m² • ≤ 10 años</span>
                </div>
                <div class="header-meta" id="headerMeta">Cartera Activa de Departamentos y PHs (≥ 50 m², hasta 10 años, hasta USD 125k) en Zonas Seleccionadas de CABA</div>
            </div>
            <div class="action-buttons">
                <button class="btn" onclick="exportToCSV()">📥 Exportar CSV</button>
                <button class="btn" onclick="exportToJSON()">📋 Exportar JSON</button>
            </div>
        </header>

        <!-- NAVIGATION TABS -->
        <div class="nav-tabs">
            <button class="nav-tab active" id="tabOpportunities" onclick="switchMainTab('opportunities')">
                🔥 Oportunidades en Cartera (<span id="tabCount">0</span>)
            </button>
            <button class="nav-tab" id="tabAnalytics" onclick="switchMainTab('analytics')">
                📈 Mercado & Analytics CABA
            </button>
        </div>

        <!-- ==================== TAB 1: OPPORTUNITIES ==================== -->
        <div id="sectionOpportunities">
            <!-- KPI METRICS -->
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-label">Oportunidades en Cartera</div>
                    <div class="kpi-value" id="kpiTotal">0</div>
                    <div class="kpi-sub" id="kpiNewSub">0 nuevas hoy</div>
                </div>
                <div class="kpi-card flame">
                    <div class="kpi-label">Super Oportunidades</div>
                    <div class="kpi-value" id="kpiSuper">0</div>
                    <div class="kpi-sub">> 25% descuento vs barrio</div>
                </div>
                <div class="kpi-card green">
                    <div class="kpi-label">Precio Mínimo</div>
                    <div class="kpi-value" id="kpiMinPrice">-</div>
                    <div class="kpi-sub" id="kpiContactedSub">0 ya contactadas</div>
                </div>
                <div class="kpi-card purple">
                    <div class="kpi-label">Promedio USD / m²</div>
                    <div class="kpi-value" id="kpiAvgSqm">-</div>
                    <div class="kpi-sub">En avisos filtrados</div>
                </div>
            </div>

            <!-- FILTERS -->
            <div class="toolbar">
                <div class="filters-grid">
                    <div class="filter-group">
                        <label>Buscar (Palabra clave / Calle)</label>
                        <input type="text" id="filterSearch" class="input-control" placeholder="Ej: Palermo, Balcón, Reciclado...">
                    </div>
                    <div class="filter-group">
                        <label>Antigüedad en Cartera</label>
                        <select id="filterAntiquity" class="input-control">
                            <option value="ALL">Todo el histórico (10 días)</option>
                            <option value="TODAY">🕒 Nuevas de Hoy</option>
                            <option value="2DAYS">📅 Últimas 48 horas (2 días)</option>
                            <option value="5DAYS">📅 Últimos 5 días</option>
                            <option value="7DAYS">📅 Últimos 7 días</option>
                        </select>
                    </div>
                    <div class="filter-group">
                        <label>Barrio</label>
                        <select id="filterBarrio" class="input-control">
                            <option value="ALL">Todos los barrios</option>
                        </select>
                    </div>
                    <div class="filter-group">
                        <label>Precio Máximo (USD)</label>
                        <input type="number" id="filterMaxPrice" class="input-control" placeholder="Ej: 125000" step="5000">
                    </div>
                    <div class="filter-group">
                        <label>Máximo USD / m²</label>
                        <input type="number" id="filterMaxSqm" class="input-control" placeholder="Ej: 2500" step="100">
                    </div>
                    <div class="filter-group">
                        <label>Ambientes Mínimos</label>
                        <select id="filterAmbientes" class="input-control">
                            <option value="0">Cualquiera (≥ 50 m²)</option>
                            <option value="2">2 Ambientes</option>
                            <option value="3">3+ Ambientes</option>
                        </select>
                    </div>
                    <div class="filter-group">
                        <label>Ordenar Por</label>
                        <select id="sortBy" class="input-control">
                            <option value="score_desc">🏆 Mayor Oportunidad (Score)</option>
                            <option value="views_desc">👁️ Más Vistos (Mayor Demanda)</option>
                            <option value="newest_desc">🕒 Más Recientes Primero</option>
                            <option value="price_asc">💲 Precio: Menor a Mayor</option>
                            <option value="sqm_asc">📐 USD/m²: Menor a Mayor</option>
                            <option value="m2_desc">🏢 Superficie: Mayor a Menor</option>
                            <option value="discount_desc">🏷️ Mayor Descuento %</option>
                        </select>
                    </div>
                </div>

                <div class="toggles-row">
                    <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                        <label class="checkbox-label">
                            <input type="checkbox" id="chkOnlySuper"> 🔥 Sólo Super Oportunidades
                        </label>
                        <label class="checkbox-label">
                            <input type="checkbox" id="chkHideContacted"> 🙈 Ocultar ya contactadas
                        </label>
                        <label class="checkbox-label">
                            <input type="checkbox" id="chkOnlyContacted"> ✅ Sólo ya contactadas
                        </label>
                        <label class="checkbox-label">
                            <input type="checkbox" id="chkOnlyFavs"> ⭐ Sólo Favoritos
                        </label>
                    </div>
                    <div>
                        <button class="btn" onclick="resetFilters()">↺ Restablecer Filtros</button>
                    </div>
                </div>
            </div>

            <!-- VIEW CONTROLS -->
            <div class="view-controls">
                <div class="results-count" id="resultsCount">Mostrando 0 propiedades</div>
                <div class="view-toggle">
                    <button class="view-btn active" id="btnViewCards" onclick="switchView('cards')">⊞ Tarjetas</button>
                    <button class="view-btn" id="btnViewTable" onclick="switchView('table')">☰ Tabla</button>
                </div>
            </div>

            <!-- CARDS CONTAINER -->
            <div id="propertyGrid" class="property-grid"></div>

            <!-- TABLE CONTAINER -->
            <div id="tableView" class="table-view">
                <table>
                    <thead>
                        <tr>
                            <th>Foto</th>
                            <th>Estado</th>
                            <th>Barrio / Ubicación</th>
                            <th>Precio</th>
                            <th>USD / m²</th>
                            <th>Superficie</th>
                            <th>Amb.</th>
                            <th>Vistas / Demanda</th>
                            <th>Detección</th>
                            <th>Descuento</th>
                            <th>Score</th>
                            <th>Acción</th>
                        </tr>
                    </thead>
                    <tbody id="tableBody"></tbody>
                </table>
            </div>

            <!-- EMPTY STATE -->
            <div id="emptyState" class="empty-state" style="display: none;">
                <div class="empty-icon">🔍</div>
                <h3>No se encontraron propiedades</h3>
                <p>Prueba ajustando o relajando los filtros de búsqueda.</p>
            </div>
        </div>

        <!-- ==================== TAB 2: MARKET ANALYTICS ==================== -->
        <div id="sectionAnalytics" style="display: none;">
            <!-- MACRO MARKET METRICS WITH TOOLTIPS -->
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-label">
                        <span>M² Promedio Oportunidades</span>
                        <span class="info-tip">i<span class="info-tip-text">Valor medio por metro cuadrado de los departamentos calificados como oportunidad en CABA.</span></span>
                    </div>
                    <div class="kpi-value" id="macroAvgSqm">USD 0</div>
                    <div class="kpi-sub">En toda la muestra analizada</div>
                </div>
                <div class="kpi-card green">
                    <div class="kpi-label">
                        <span>Mediana de Precio CABA</span>
                        <span class="info-tip">i<span class="info-tip-text">Precio central de la cartera; el 50% de las oportunidades cuesta menos que este importe (elimina distorsión de extremos).</span></span>
                    </div>
                    <div class="kpi-value" id="macroMedianPrice">USD 0</div>
                    <div class="kpi-sub">Precio central de la oferta</div>
                </div>
                <div class="kpi-card flame">
                    <div class="kpi-label">
                        <span>Descuento Promedio</span>
                        <span class="info-tip">i<span class="info-tip-text">Rebaja porcentual media frente al precio de referencia zonal (benchmark) de cada barrio.</span></span>
                    </div>
                    <div class="kpi-value" id="macroAvgDiscount">0%</div>
                    <div class="kpi-sub">Respecto a benchmarks de barrio</div>
                </div>
                <div class="kpi-card indigo">
                    <div class="kpi-label">
                        <span>Superficie Media</span>
                        <span class="info-tip">i<span class="info-tip-text">Tamaño total promedio en metros cuadrados de las unidades relevadas en la cartera.</span></span>
                    </div>
                    <div class="kpi-value" id="macroAvgM2">0 m²</div>
                    <div class="kpi-sub">Tamaño promedio ofertado</div>
                </div>
            </div>

            <!-- EXPERT INSIGHTS RADAR -->
            <h2 style="font-size: 20px; font-weight: 800; margin-bottom: 16px; color: var(--text-primary); display: flex; align-items: center; gap: 8px;">
                <span>🎯 Radar del Experto Inmobiliario</span>
                <span class="brand-badge">Zonaprop Market Insights</span>
            </h2>
            <div id="insightsList" class="insights-list"></div>

            <!-- ==================== ARTISANAL CABA 2D PLANO (WITH PAN & ZOOM) ==================== -->
            <div class="artisan-map-wrapper">
                <div class="map-header-row">
                    <div>
                        <h2 style="font-size: 19px; font-weight: 800; color: var(--text-primary); display: flex; align-items: center; gap: 8px;">
                            <span>🗺️ Plano Territorial Arquitectónico de CABA</span>
                            <span class="brand-badge">Plano Interactivo 2D</span>
                        </h2>
                        <p style="font-size: 13px; color: var(--text-secondary); margin-top: 3px;">
                            Usa la rueda o los botones para hacer zoom y arrastra para recorrer la Ciudad. Haz clic en un barrio para centrar el plano en él.
                        </p>
                    </div>

                    <!-- MODE CONTROLS -->
                    <div style="display: flex; gap: 6px; flex-wrap: wrap; align-items: center;">
                        <button class="btn active" id="btnModeScore" onclick="setMapHeatMode('score')">🎯 Oportunidades</button>
                        <button class="btn" id="btnModeCheapest" onclick="setMapHeatMode('cheapest')">🏷️ Más Baratos</button>
                        <button class="btn" id="btnModePrime" onclick="setMapHeatMode('prime')">💰 Zonas Prime</button>
                        <button class="btn" id="btnModeViews" onclick="setMapHeatMode('views')">👁️ Más Vistos</button>
                    </div>
                </div>

                <!-- MAP CANVAS VIEWPORT (WITH DRAG / PAN & ZOOM) -->
                <div class="map-stage-viewport" id="mapViewport">
                    <div class="map-instruction-pill">
                        <span>🖐️ Arrastra para mover &bull; 🔍 Rueda o botones para Zoom &bull; 🎯 Clic para centrar</span>
                    </div>

                    <div class="rio-label">RÍO DE LA PLATA 🌊</div>
                    
                    <svg class="caba-svg-canvas" id="cabaSvg" viewBox="0 0 920 820">
                        <defs>
                            <!-- Architectural grid pattern -->
                            <pattern id="archGrid" width="30" height="30" patternUnits="userSpaceOnUse">
                                <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(255, 255, 255, 0.03)" stroke-width="1"/>
                            </pattern>
                        </defs>

                        <!-- Background Blueprint Grid -->
                        <rect width="920" height="820" fill="url(#archGrid)" />

                        <!-- Zoom / Pan Transform Wrapper Group -->
                        <g id="cabaZoomGroup" transform="translate(0, 0) scale(1)">
                            <g id="cabaBarriosGroup"></g>
                        </g>
                    </svg>

                    <!-- FLOATING HOVER TOOLTIP -->
                    <div class="artisan-tooltip" id="mapTooltip"></div>

                    <!-- ZOOM WIDGET CONTROLS -->
                    <div class="map-zoom-controls">
                        <button class="zoom-btn" onclick="zoomMap(1.25)" title="Acercar (+)">+</button>
                        <button class="zoom-btn" onclick="zoomMap(0.80)" title="Alejar (−)">−</button>
                        <button class="zoom-btn reset-zoom-btn" onclick="resetMapZoom()" title="Restablecer Vista (100%)">↺</button>
                        <span id="zoomLevelDisplay" style="font-size:11px; font-weight:700; color:var(--text-secondary); margin-left:4px;">100%</span>
                    </div>
                </div>

                <!-- MAP LEGEND -->
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px; font-size: 12px; color: var(--text-secondary); flex-wrap: wrap; gap: 8px;">
                    <span id="mapLegendLabel">🎯 Intensidad: Concentración de Oportunidades y Descuento</span>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span>Bajo</span>
                        <div id="mapLegendGradient" style="width: 140px; height: 10px; border-radius: 5px; background: linear-gradient(90deg, rgba(56, 189, 248, 0.3), rgba(16, 185, 129, 0.8), rgba(249, 115, 22, 0.95));"></div>
                        <span>Alto</span>
                    </div>
                </div>
            </div>

            <!-- ANALYTICS GRID: BARRIO COMPARATOR (VS HASTA 3) + CLEAN PRICE DISTRIBUTION -->
            <div class="analytics-grid">
                <!-- COMPARATIVA DIRECTA ENTRE BARRIOS (VS) - REDISEÑADO CON BAJA CARGA COGNITIVA -->
                <div class="chart-box" style="display: flex; flex-direction: column;">
                    <div class="chart-title">
                        <span style="display: flex; align-items: center; gap: 8px;">
                            <span>⚔️ Comparativa Directa entre Barrios (VS)</span>
                            <span class="brand-badge">Hasta 3 Zonas</span>
                            <span class="info-tip">i<span class="info-tip-text">Permite comparar el posicionamiento, precio por m², descuento y rotación de hasta 3 barrios de CABA.</span></span>
                        </span>
                        <small style="font-size:12px; color:var(--text-muted);">Selecciona zonas de la A a la Z</small>
                    </div>

                    <!-- SELECTORS (A-Z) -->
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin-bottom: 16px;">
                        <div>
                            <label style="font-size: 11px; font-weight: 700; color: var(--accent-primary); display: block; margin-bottom: 4px;">🔵 BARRIO 1</label>
                            <select id="vsBarrio1" class="input-control" style="width: 100%; font-weight: 700;" onchange="renderBarriosVS()"></select>
                        </div>
                        <div>
                            <label style="font-size: 11px; font-weight: 700; color: var(--accent-green); display: block; margin-bottom: 4px;">🟢 BARRIO 2</label>
                            <select id="vsBarrio2" class="input-control" style="width: 100%; font-weight: 700;" onchange="renderBarriosVS()"></select>
                        </div>
                        <div>
                            <label style="font-size: 11px; font-weight: 700; color: var(--accent-purple); display: block; margin-bottom: 4px;">🟣 BARRIO 3 (OPCIONAL)</label>
                            <select id="vsBarrio3" class="input-control" style="width: 100%; font-weight: 700;" onchange="renderBarriosVS()">
                                <option value="">-- Ninguno (Comparar 2) --</option>
                            </select>
                        </div>
                    </div>

                    <!-- COMPARISON MATRIX CONTAINER -->
                    <div id="vsMatrixContainer" style="flex-grow: 1;"></div>
                </div>

                <!-- PRICE DISTRIBUTION DOUGHNUT (CLEAN WITH EMBEDDED PERCENTAGES) -->
                <div class="chart-box" style="display: flex; flex-direction: column;">
                    <div class="chart-title">
                        <span>🥧 Distribución de Oferta por Precio</span>
                        <small style="font-size:12px; color:var(--text-muted);">Porcentaje Real</small>
                    </div>
                    <div class="chart-container" style="height: 280px;">
                        <canvas id="chartDistribution"></canvas>
                    </div>
                </div>
            </div>

            <!-- TYPOLOGY BREAKDOWN -->
            <h2 style="font-size: 20px; font-weight: 800; margin-bottom: 16px; color: var(--text-primary);">
                🏢 Análisis por Tipología de Inmueble (Demanda, Vistas y Velocidad de Venta)
            </h2>
            <div id="typologyGrid" class="typology-grid"></div>

            <!-- NEIGHBORHOOD HEATMAP TABLE (SORTABLE HEADERS & RESPONSIVE SCROLL) -->
            <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 12px; flex-wrap: wrap; gap: 10px;">
                <div>
                    <h2 style="font-size: 20px; font-weight: 800; color: var(--text-primary);">
                        🗺️ Ranking y Mapa de Demanda de Barrios en CABA
                    </h2>
                    <p style="font-size: 13px; color: var(--text-secondary); margin-top: 2px;">
                        Ordenado alfabéticamente por defecto. Haz clic en cualquier columna para reordenar de mayor a menor o viceversa.
                    </p>
                </div>
            </div>

            <div class="table-view" style="display: block; margin-bottom: 28px;">
                <table>
                    <thead>
                        <tr>
                            <th class="sortable-th active-sort" onclick="sortRankingTable('name')" style="min-width: 120px;">Barrio <span class="sort-icon" id="sortIcon_name">▲</span></th>
                            <th class="sortable-th" onclick="sortRankingTable('count')" style="min-width: 75px; text-align: center;">Avisos <span class="sort-icon" id="sortIcon_count">⇅</span></th>
                            <th class="sortable-th" onclick="sortRankingTable('avg_usd_m2')" style="min-width: 95px;">
                                USD / m²<br>Promedio <span class="info-tip">i<span class="info-tip-text">Valor promedio por m² de las oportunidades detectadas en el barrio.</span></span> <span class="sort-icon" id="sortIcon_avg_usd_m2">⇅</span>
                            </th>
                            <th class="sortable-th" onclick="sortRankingTable('benchmark_usd_m2')" style="min-width: 95px;">
                                Benchmark<br>Barrio <span class="info-tip">i<span class="info-tip-text">Cotización histórica promedio del m² en la zona según Zonaprop.</span></span> <span class="sort-icon" id="sortIcon_benchmark_usd_m2">⇅</span>
                            </th>
                            <th class="sortable-th" onclick="sortRankingTable('avg_discount_pct')" style="min-width: 85px;">
                                Descuento<br>Medio <span class="info-tip">i<span class="info-tip-text">Ahorro porcentual promedio frente al valor benchmark del barrio.</span></span> <span class="sort-icon" id="sortIcon_avg_discount_pct">⇅</span>
                            </th>
                            <th class="sortable-th" onclick="sortRankingTable('avg_views')" style="min-width: 115px;">
                                Vistas Prom. /<br>Demanda <span class="info-tip">i<span class="info-tip-text">Estimación mensual de interesados y visitas que reciben los avisos en el barrio.</span></span> <span class="sort-icon" id="sortIcon_avg_views">⇅</span>
                            </th>
                            <th class="sortable-th" onclick="sortRankingTable('min_price')" style="min-width: 85px;">Ticket<br>Mínimo <span class="sort-icon" id="sortIcon_min_price">⇅</span></th>
                            <th class="sortable-th" onclick="sortRankingTable('avg_expenses')" style="min-width: 85px;">Expensas<br>Prom. <span class="sort-icon" id="sortIcon_avg_expenses">⇅</span></th>
                            <th class="sortable-th" onclick="sortRankingTable('super_deals_count')" style="min-width: 85px; text-align: center;">Super<br>Oportunidades <span class="sort-icon" id="sortIcon_super_deals_count">⇅</span></th>
                            <th class="sortable-th" onclick="sortRankingTable('liquidity_score')" style="min-width: 110px;">
                                Liquidez /<br>Reventa <span class="info-tip">i<span class="info-tip-text">Puntaje (0-100) que estima la velocidad de salida y rotación comercial de reventa.</span></span> <span class="sort-icon" id="sortIcon_liquidity_score">⇅</span>
                            </th>
                        </tr>
                    </thead>
                    <tbody id="heatmapTableBody"></tbody>
                </table>
            </div>
        </div>

        <footer>
            <p>Zonaprop Hunter CABA &bull; Cartera Histórica 10 Días &bull; Generado el <span id="footerDate"></span></p>
        </footer>
    </div>

    <!-- DATA INJECTION -->
    <script>
        const RAW_DATA = __DATA_PLACEHOLDER__;
        const MARKET_ANALYTICS = __ANALYTICS_PLACEHOLDER__;
        const CABA_SVG_DATA = __CABA_SVG_PLACEHOLDER__;
        const GENERATION_TIME = "__TIMESTAMP_PLACEHOLDER__";

        let currentView = 'cards';
        let currentTab = 'opportunities';
        let favorites = JSON.parse(localStorage.getItem('zonaprop_favs') || '[]');
        let contacted = JSON.parse(localStorage.getItem('zonaprop_contacted') || '[]');
        let chartsInitialized = false;

        let currentMapMode = 'score';
        // Orden alfabético por defecto (A-Z) según requerimiento
        let rankingSortCol = 'name';
        let rankingSortAsc = true;
        let vsDetailsExpanded = false;

        // Variables de Zoom y Pan (Arrastrar)
        let mapZoom = 1.0;
        let mapPanX = 0;
        let mapPanY = 0;
        let isPanning = false;
        let panStartX = 0;
        let panStartY = 0;
        let didPanMove = false;

        // Mapeo de subzonas o nombres de Zonaprop a los 48 polígonos oficiales de CABA
        const SUBZONE_TO_BARRIO = {
            'barrio norte': 'Recoleta', 'recoleta': 'Recoleta', 'once': 'Balvanera', 'abasto': 'Balvanera',
            'balvanera': 'Balvanera', 'congreso': 'Balvanera', 'tribunales': 'San Nicolas', 'centro': 'San Nicolas',
            'centro / microcentro': 'San Nicolas', 'microcentro': 'San Nicolas', 'san nicolas': 'San Nicolas',
            'san nicolás': 'San Nicolas', 'monserrat': 'Monserrat', 'palermo soho': 'Palermo',
            'palermo hollywood': 'Palermo', 'palermo chico': 'Palermo', 'botanico': 'Palermo',
            'botánico': 'Palermo', 'las cañitas': 'Palermo', 'las canitas': 'Palermo', 'palermo': 'Palermo',
            'belgrano r': 'Belgrano', 'belgrano c': 'Belgrano', 'belgrano': 'Belgrano', 'caballito norte': 'Caballito',
            'caballito sur': 'Caballito', 'parque centenario': 'Caballito', 'caballito': 'Caballito',
            'pompeya': 'Nueva Pompeya', 'nueva pompeya': 'Nueva Pompeya', 'lugano': 'Villa Lugano',
            'villa lugano': 'Villa Lugano'
        };

        function normalizeName(name) {
            if (!name) return "";
            return name.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase().trim();
        }

        function init() {
            const todayCount = RAW_DATA.filter(p => (p.days_ago === 0 || p.is_new)).length;
            document.getElementById('headerMeta').innerText = `Actualizado el ${new Date(GENERATION_TIME).toLocaleString('es-AR')} • ${RAW_DATA.length} oportunidades activas (Deptos y PHs ≥ 50 m² • ≤ 10 años • hasta USD 125k)`;
            document.getElementById('footerDate').innerText = new Date(GENERATION_TIME).toLocaleString('es-AR');
            document.getElementById('tabCount').innerText = RAW_DATA.length;

            // Populate Barrios dropdown
            const barrioSelect = document.getElementById('filterBarrio');
            const barrios = [...new Set(RAW_DATA.map(p => p.barrio))].sort();
            barrios.forEach(b => {
                const opt = document.createElement('option');
                opt.value = b;
                const count = RAW_DATA.filter(p => p.barrio === b).length;
                opt.innerText = `${b} (${count})`;
                barrioSelect.appendChild(opt);
            });

            // Event Listeners
            ['filterSearch', 'filterAntiquity', 'filterBarrio', 'filterMaxPrice', 'filterMaxSqm', 'filterAmbientes', 'sortBy', 'chkOnlySuper', 'chkHideContacted', 'chkOnlyContacted', 'chkOnlyFavs'].forEach(id => {
                document.getElementById(id).addEventListener('input', render);
                document.getElementById(id).addEventListener('change', render);
            });

            // Mutual exclusion for contacted filters
            document.getElementById('chkHideContacted').addEventListener('change', function() {
                if (this.checked) document.getElementById('chkOnlyContacted').checked = false;
            });
            document.getElementById('chkOnlyContacted').addEventListener('change', function() {
                if (this.checked) document.getElementById('chkHideContacted').checked = false;
            });

            render();
            renderAnalytics();
            initArtisanMap();
            setupMapPanAndZoom();
            initBarriosVS();
        }

        function switchMainTab(tab) {
            currentTab = tab;
            document.getElementById('tabOpportunities').classList.toggle('active', tab === 'opportunities');
            document.getElementById('tabAnalytics').classList.toggle('active', tab === 'analytics');
            document.getElementById('sectionOpportunities').style.display = tab === 'opportunities' ? 'block' : 'none';
            document.getElementById('sectionAnalytics').style.display = tab === 'analytics' ? 'block' : 'none';

            if (tab === 'analytics' && !chartsInitialized) {
                initCharts();
                chartsInitialized = true;
            }
        }

        function toggleFavorite(id, e) {
            if (e) e.stopPropagation();
            const idx = favorites.indexOf(id);
            if (idx > -1) favorites.splice(idx, 1);
            else favorites.push(id);
            localStorage.setItem('zonaprop_favs', JSON.stringify(favorites));
            render();
        }

        function toggleContacted(id, e) {
            if (e) e.stopPropagation();
            const idx = contacted.indexOf(id);
            if (idx > -1) contacted.splice(idx, 1);
            else contacted.push(id);
            localStorage.setItem('zonaprop_contacted', JSON.stringify(contacted));
            render();
        }

        function switchView(view) {
            currentView = view;
            document.getElementById('btnViewCards').classList.toggle('active', view === 'cards');
            document.getElementById('btnViewTable').classList.toggle('active', view === 'table');
            document.getElementById('propertyGrid').style.display = view === 'cards' ? 'grid' : 'none';
            document.getElementById('tableView').style.display = view === 'table' ? 'block' : 'none';
        }

        function resetFilters() {
            document.getElementById('filterSearch').value = '';
            document.getElementById('filterAntiquity').value = 'ALL';
            document.getElementById('filterBarrio').value = 'ALL';
            document.getElementById('filterMaxPrice').value = '';
            document.getElementById('filterMaxSqm').value = '';
            document.getElementById('filterAmbientes').value = '0';
            document.getElementById('sortBy').value = 'score_desc';
            document.getElementById('chkOnlySuper').checked = false;
            document.getElementById('chkHideContacted').checked = false;
            document.getElementById('chkOnlyContacted').checked = false;
            document.getElementById('chkOnlyFavs').checked = false;
            render();
        }

        function filterData() {
            const query = document.getElementById('filterSearch').value.toLowerCase().trim();
            const antiquity = document.getElementById('filterAntiquity').value;
            const barrio = document.getElementById('filterBarrio').value;
            const maxPrice = parseFloat(document.getElementById('filterMaxPrice').value) || Infinity;
            const maxSqm = parseFloat(document.getElementById('filterMaxSqm').value) || Infinity;
            const minAmb = parseInt(document.getElementById('filterAmbientes').value) || 0;
            const onlySuper = document.getElementById('chkOnlySuper').checked;
            const hideContacted = document.getElementById('chkHideContacted').checked;
            const onlyContacted = document.getElementById('chkOnlyContacted').checked;
            const onlyFavs = document.getElementById('chkOnlyFavs').checked;
            const sortBy = document.getElementById('sortBy').value;

            return RAW_DATA.filter(p => {
                if (query && !`${p.title} ${p.location} ${p.barrio} ${p.address} ${p.features_raw}`.toLowerCase().includes(query)) return false;
                if (barrio !== 'ALL' && p.barrio !== barrio) return false;
                if (p.price_val > maxPrice) return false;
                if (p.usd_m2 > maxSqm) return false;
                if (minAmb > 0 && (p.ambientes || 0) < minAmb) return false;
                if (onlySuper && p.opportunity_score < 75 && !p.badge_text.includes('Super')) return false;
                
                const daysAgo = (typeof p.days_ago === 'number') ? p.days_ago : 0;
                if (antiquity === 'TODAY' && daysAgo !== 0 && !p.is_new) return false;
                if (antiquity === '2DAYS' && daysAgo > 1) return false;
                if (antiquity === '5DAYS' && daysAgo > 4) return false;
                if (antiquity === '7DAYS' && daysAgo > 6) return false;

                const isCont = contacted.includes(p.id);
                if (hideContacted && isCont) return false;
                if (onlyContacted && !isCont) return false;

                if (onlyFavs && !favorites.includes(p.id)) return false;
                return true;
            }).sort((a, b) => {
                if (sortBy === 'score_desc') return b.opportunity_score - a.opportunity_score;
                if (sortBy === 'views_desc') return (b.user_views || 0) - (a.user_views || 0);
                if (sortBy === 'newest_desc') return (a.days_ago || 0) - (b.days_ago || 0);
                if (sortBy === 'price_asc') return a.price_val - b.price_val;
                if (sortBy === 'sqm_asc') return a.usd_m2 - b.usd_m2;
                if (sortBy === 'm2_desc') return (b.m2_tot || 0) - (a.m2_tot || 0);
                if (sortBy === 'discount_desc') return (b.discount_pct || 0) - (a.discount_pct || 0);
                return 0;
            });
        }

        function render() {
            const data = filterData();

            // Update KPIs
            document.getElementById('kpiTotal').innerText = data.length;
            const newTodayCount = data.filter(p => p.days_ago === 0 || p.is_new).length;
            document.getElementById('kpiNewSub').innerText = `${newTodayCount} detectadas hoy`;
            const superCount = data.filter(p => p.opportunity_score >= 75 || p.badge_text.includes('Super')).length;
            document.getElementById('kpiSuper').innerText = superCount;

            const totalContactedInView = data.filter(p => contacted.includes(p.id)).length;
            document.getElementById('kpiContactedSub').innerText = `${totalContactedInView} ya contactadas`;

            if (data.length > 0) {
                const minP = Math.min(...data.map(p => p.price_val));
                document.getElementById('kpiMinPrice').innerText = `USD ${minP.toLocaleString('es-AR')}`;
                const avgSqm = Math.round(data.reduce((acc, p) => acc + p.usd_m2, 0) / data.length);
                document.getElementById('kpiAvgSqm').innerText = `USD ${avgSqm.toLocaleString('es-AR')}`;
            } else {
                document.getElementById('kpiMinPrice').innerText = '-';
                document.getElementById('kpiAvgSqm').innerText = '-';
            }

            document.getElementById('resultsCount').innerText = `Mostrando ${data.length} de ${RAW_DATA.length} oportunidades en cartera`;
            document.getElementById('emptyState').style.display = data.length === 0 ? 'block' : 'none';

            // Render Cards
            const grid = document.getElementById('propertyGrid');
            grid.innerHTML = data.map(p => {
                const isFav = favorites.includes(p.id);
                const isCont = contacted.includes(p.id);
                const defaultImg = "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=500&auto=format&fit=crop&q=60";
                const imgUrl = p.image || defaultImg;
                
                let ageBadge = '<span class="badge badge-new">✨ Nueva Hoy</span>';
                if (typeof p.days_ago === 'number' && p.days_ago > 0) {
                    ageBadge = `<span class="badge badge-date">📅 Hace ${p.days_ago} ${p.days_ago === 1 ? 'día' : 'días'}</span>`;
                }

                const viewsText = p.user_views ? `👁️ ${p.user_views} personas vieron este aviso (últimos 30 días)` : '👁️ Alta demanda comercial';
                
                return `
                <div class="property-card ${isCont ? 'is-contacted' : ''}">
                    <div class="card-img-wrapper">
                        <img src="${imgUrl}" alt="Foto propiedad" class="card-img" onerror="this.src='${defaultImg}'" loading="lazy">
                        <div class="badge-container">
                            <span class="badge ${p.badge_class}">${p.badge_text}</span>
                            ${isCont ? '<span class="badge badge-contacted">✅ Ya Contactada</span>' : ''}
                            ${ageBadge}
                        </div>
                        <div class="score-pill">Score: ${p.opportunity_score}/100</div>
                    </div>
                    <div class="card-body">
                        <div class="card-price-row">
                            <span class="card-price">${p.price_usd_formatted}</span>
                            <span class="card-sqm-price">${p.usd_m2_formatted}</span>
                        </div>
                        <div class="card-expenses">${p.expenses_raw || 'Expensas no especificadas'}</div>
                        
                        <div class="card-features">
                            ${p.m2_tot ? `<span class="feature-chip">📐 ${p.m2_tot} m²</span>` : ''}
                            ${p.building_age_formatted ? `<span class="feature-chip">🏗️ ${p.building_age_formatted}</span>` : ''}
                            ${p.ambientes ? `<span class="feature-chip">🚪 ${p.ambientes} amb</span>` : ''}
                            ${p.dormitorios ? `<span class="feature-chip">🛏️ ${p.dormitorios} dorm</span>` : ''}
                            ${p.banos ? `<span class="feature-chip">🚿 ${p.banos} baño</span>` : ''}
                            ${p.cocheras ? `<span class="feature-chip">🚗 Cochera</span>` : ''}
                        </div>

                        <div class="card-location">📍 ${p.barrio} ${p.address ? '• ' + p.address : ''}</div>
                        <div class="card-discount">
                            ${p.discount_pct > 0 ? `🟢 ${p.discount_pct}% más barato que el promedio de ${p.barrio} (${p.benchmark_formatted})` : `⚪ En línea con el promedio de ${p.barrio}`}
                        </div>

                        <div class="card-views-row">
                            <span>${viewsText}</span>
                        </div>

                        <div class="card-actions">
                            <a href="${p.link}" target="_blank" rel="noopener noreferrer" class="card-btn card-btn-view">Ver en Zonaprop ↗</a>
                            <button class="contact-btn ${isCont ? 'active' : ''}" onclick="toggleContacted('${p.id}', event)" title="${isCont ? 'Desmarcar contactada' : 'Marcar como ya contactada'}">
                                ${isCont ? '✅ Contactada' : '📞 Contactar'}
                            </button>
                            <button class="fav-btn ${isFav ? 'active' : ''}" onclick="toggleFavorite('${p.id}', event)" title="Guardar en favoritos">${isFav ? '★' : '☆'}</button>
                        </div>
                    </div>
                </div>
                `;
            }).join('');

            // Render Table
            const tbody = document.getElementById('tableBody');
            tbody.innerHTML = data.map(p => {
                const isFav = favorites.includes(p.id);
                const isCont = contacted.includes(p.id);
                const defaultImg = "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=100&auto=format&fit=crop&q=60";
                const imgUrl = p.image || defaultImg;
                const ageLabel = (p.days_ago === 0 || p.is_new) ? '✨ Hoy' : `Hace ${p.days_ago}d`;

                return `
                <tr class="${isCont ? 'is-contacted' : ''}">
                    <td><img src="${imgUrl}" class="table-thumb" onerror="this.src='${defaultImg}'"></td>
                    <td>
                        <button class="contact-btn ${isCont ? 'active' : ''}" style="padding:4px 8px; font-size:11px;" onclick="toggleContacted('${p.id}', event)">
                            ${isCont ? '✅ Contactada' : '📞 Marcar'}
                        </button>
                    </td>
                    <td>
                        <strong>${p.barrio}</strong><br>
                        <small style="color:var(--text-muted)">${p.address || p.location}</small>
                    </td>
                    <td><strong>${p.price_usd_formatted}</strong></td>
                    <td style="color:var(--accent-green)"><strong>${p.usd_m2_formatted}</strong></td>
                    <td>
                        ${p.m2_tot || '-'} m²<br>
                        <small style="color:var(--text-muted)">🏗️ ${p.building_age_formatted || '≤ 10 años'}</small>
                    </td>
                    <td>${p.ambientes || '-'} amb</td>
                    <td>
                        <span style="color:var(--accent-primary); font-weight:700;">👁️ ${p.user_views ? p.user_views + ' personas' : 'Alta'}</span>
                    </td>
                    <td><small style="color:var(--accent-primary); font-weight:700;">${ageLabel}</small></td>
                    <td>
                        <span style="color:${p.discount_pct > 0 ? 'var(--accent-green)' : 'var(--text-muted)'}">
                            ${p.discount_pct > 0 ? '+' : ''}${p.discount_pct}%
                        </span>
                    </td>
                    <td><span class="badge ${p.badge_class}">${p.opportunity_score} pts</span></td>
                    <td>
                        <div style="display:flex; gap:6px;">
                            <a href="${p.link}" target="_blank" rel="noopener noreferrer" class="btn btn-primary" style="padding:4px 8px; font-size:11px;">Ver ↗</a>
                            <button class="fav-btn ${isFav ? 'active' : ''}" style="width:28px; height:28px; font-size:12px;" onclick="toggleFavorite('${p.id}', event)">${isFav ? '★' : '☆'}</button>
                        </div>
                    </td>
                </tr>
                `;
            }).join('');
        }

        // ==================== ARTISANAL CABA 2D PLANO LOGIC ====================
        function initArtisanMap() {
            if (!CABA_SVG_DATA) return;
            const container = document.getElementById('cabaBarriosGroup');
            if (!container) return;

            const nList = MARKET_ANALYTICS.neighborhoods || [];
            const dataByBarrio = {};

            nList.forEach(item => {
                const norm = normalizeName(item.name);
                const officialName = SUBZONE_TO_BARRIO[norm] || item.name;
                dataByBarrio[normalizeName(officialName)] = item;
            });

            const benchmarks = nList.map(x => x.benchmark_usd_m2 || 1900);
            const maxBench = Math.max(...benchmarks, 2800);
            const minBench = Math.min(...benchmarks, 1100);

            const viewsList = nList.map(x => x.avg_views || 950);
            const maxViews = Math.max(...viewsList, 2200);
            const minViews = Math.min(...viewsList, 500);

            const sqms = nList.filter(x => x.count > 0).map(x => x.avg_usd_m2 || 1700);
            const maxSqm = sqms.length > 0 ? Math.max(...sqms, 2100) : 2100;
            const minSqm = sqms.length > 0 ? Math.min(...sqms, 1200) : 1200;

            container.innerHTML = Object.entries(CABA_SVG_DATA).map(([bName, data]) => {
                const norm = normalizeName(bName);
                const mData = dataByBarrio[norm];
                const count = mData ? mData.count : 0;
                const score = mData ? mData.opportunity_density_score : 15;
                const avgSqm = mData ? mData.avg_usd_m2 : 0;
                const bench = mData ? mData.benchmark_usd_m2 : 1900;
                const views = mData ? mData.avg_views : (bName === 'Palermo' ? 2450 : (bName === 'Caballito' ? 2200 : 1000));

                let normVal = 0.5;
                if (currentMapMode === 'score') {
                    normVal = count > 0 ? (score / 100) : 0.12;
                } else if (currentMapMode === 'cheapest') {
                    normVal = avgSqm > 0 ? 1 - ((avgSqm - minSqm) / Math.max(1, maxSqm - minSqm)) : 0.2;
                } else if (currentMapMode === 'prime') {
                    normVal = (bench - minBench) / Math.max(1, maxBench - minBench);
                } else if (currentMapMode === 'views') {
                    normVal = (views - minViews) / Math.max(1, maxViews - minViews);
                }

                const color = getPlanoColor(normVal, currentMapMode, count > 0);
                const strokeColor = count > 0 ? color : 'rgba(56, 189, 248, 0.25)';
                const strokeWidth = count > 0 ? '1.8' : '1.0';

                const cx = data.center[0];
                const cy = data.center[1];

                const labelHtml = count > 0 ? `
                    <text class="barrio-svg-label" x="${cx}" y="${cy - 3}" style="fill:#fff; font-weight:800; font-size:10px;">${bName}</text>
                    <text class="barrio-svg-label" x="${cx}" y="${cy + 9}" style="fill:${color}; font-size:9px; font-weight:800;">${count} ${count === 1 ? 'aviso' : 'avisos'}</text>
                ` : `
                    <text class="barrio-svg-label" x="${cx}" y="${cy + 3}">${bName}</text>
                `;

                return `
                <g class="barrio-polygon-group" data-barrio="${bName}" 
                   onmousemove="showArtisanTooltip(event, '${bName}')" 
                   onmouseleave="hideArtisanTooltip()" 
                   onclick="centerOnBarrio('${bName}')">
                    <path class="barrio-poly" d="${data.path}" 
                          fill="${color}" fill-opacity="${count > 0 ? '0.78' : '0.28'}" 
                          stroke="${strokeColor}" stroke-width="${strokeWidth}" />
                    ${labelHtml}
                </g>
                `;
            }).join('');
        }

        function getPlanoColor(v, mode, hasDeals) {
            const val = Math.max(0, Math.min(1, v));
            if (!hasDeals && mode === 'score') return 'rgba(30, 41, 59, 0.4)';

            if (mode === 'score') {
                return val > 0.6 ? '#f97316' : (val > 0.3 ? '#10b981' : '#38bdf8');
            } else if (mode === 'cheapest') {
                return val > 0.6 ? '#10b981' : (val > 0.3 ? '#38bdf8' : '#818cf8');
            } else if (mode === 'prime') {
                return val > 0.6 ? '#eab308' : (val > 0.3 ? '#a855f7' : '#6366f1');
            } else {
                return val > 0.6 ? '#ef4444' : (val > 0.3 ? '#f97316' : '#eab308');
            }
        }

        function setMapHeatMode(mode) {
            currentMapMode = mode;
            ['btnModeScore', 'btnModeCheapest', 'btnModePrime', 'btnModeViews'].forEach(id => {
                document.getElementById(id).classList.remove('active');
            });

            const modeBtnMap = {
                'score': 'btnModeScore',
                'cheapest': 'btnModeCheapest',
                'prime': 'btnModePrime',
                'views': 'btnModeViews'
            };
            document.getElementById(modeBtnMap[mode]).classList.add('active');

            const labels = {
                'score': '🎯 Intensidad: Concentración de Oportunidades y Descuento en Cartera',
                'cheapest': '🏷️ Intensidad: Zonas Más Económicas (Menor USD/m² de Oportunidad)',
                'prime': '💰 Intensidad: Zonas Prime / Mayor Valor de Mercado (Benchmark Zonal)',
                'views': '👁️ Intensidad: Barrios Más Vistos y Mayor Rotación Comercial'
            };
            document.getElementById('mapLegendLabel').innerText = labels[mode];
            initArtisanMap();
        }

        // ==================== PAN & ZOOM ENGINE (ARRASTRAR Y ZOOM CON LÍMITES) ====================
        function clampMapBounds() {
            const maxBoundX = 400 * mapZoom + 150;
            const maxBoundY = 360 * mapZoom + 120;
            
            mapPanX = Math.max(-maxBoundX, Math.min(maxBoundX, mapPanX));
            mapPanY = Math.max(-maxBoundY, Math.min(maxBoundY, mapPanY));
        }

        function setupMapPanAndZoom() {
            const viewport = document.getElementById('mapViewport');
            if (!viewport) return;

            viewport.addEventListener('wheel', function(e) {
                e.preventDefault();
                const factor = e.deltaY < 0 ? 1.15 : 0.87;
                zoomMap(factor, e);
            }, { passive: false });

            viewport.addEventListener('mousedown', function(e) {
                if (e.button !== 0) return;
                isPanning = true;
                didPanMove = false;
                panStartX = e.clientX - mapPanX;
                panStartY = e.clientY - mapPanY;
                viewport.classList.add('is-dragging');
            });

            window.addEventListener('mousemove', function(e) {
                if (!isPanning) return;
                const newX = e.clientX - panStartX;
                const newY = e.clientY - panStartY;
                if (Math.abs(newX - mapPanX) > 4 || Math.abs(newY - mapPanY) > 4) {
                    didPanMove = true;
                    hideArtisanTooltip();
                }
                mapPanX = newX;
                mapPanY = newY;
                clampMapBounds();
                applyMapTransform();
            });

            window.addEventListener('mouseup', function() {
                if (isPanning) {
                    isPanning = false;
                    viewport.classList.remove('is-dragging');
                    setTimeout(() => { didPanMove = false; }, 80);
                }
            });

            window.addEventListener('blur', function() {
                isPanning = false;
                didPanMove = false;
                viewport.classList.remove('is-dragging');
            });

            // Touch support
            let touchStartX = 0, touchStartY = 0;
            let initialTouchDist = 0;

            viewport.addEventListener('touchstart', function(e) {
                if (e.touches.length === 1) {
                    isPanning = true;
                    didPanMove = false;
                    touchStartX = e.touches[0].clientX - mapPanX;
                    touchStartY = e.touches[0].clientY - mapPanY;
                } else if (e.touches.length === 2) {
                    initialTouchDist = Math.hypot(
                        e.touches[0].clientX - e.touches[1].clientX,
                        e.touches[0].clientY - e.touches[1].clientY
                    );
                }
            }, { passive: true });

            viewport.addEventListener('touchmove', function(e) {
                if (e.touches.length === 1 && isPanning) {
                    const newX = e.touches[0].clientX - touchStartX;
                    const newY = e.touches[0].clientY - touchStartY;
                    if (Math.abs(newX - mapPanX) > 4 || Math.abs(newY - mapPanY) > 4) {
                        didPanMove = true;
                        hideArtisanTooltip();
                    }
                    mapPanX = newX;
                    mapPanY = newY;
                    clampMapBounds();
                    applyMapTransform();
                } else if (e.touches.length === 2) {
                    const dist = Math.hypot(
                        e.touches[0].clientX - e.touches[1].clientX,
                        e.touches[0].clientY - e.touches[1].clientY
                    );
                    if (initialTouchDist > 0) {
                        const factor = dist / initialTouchDist;
                        zoomMap(factor > 1 ? 1.04 : 0.96);
                        initialTouchDist = dist;
                    }
                }
            }, { passive: true });

            viewport.addEventListener('touchend', function() {
                isPanning = false;
                initialTouchDist = 0;
                setTimeout(() => { didPanMove = false; }, 80);
            });
        }

        function zoomMap(factor, event) {
            const prevZoom = mapZoom;
            mapZoom = Math.max(0.85, Math.min(4.5, mapZoom * factor));

            if (event && event.clientX) {
                const viewportRect = document.getElementById('mapViewport').getBoundingClientRect();
                const mouseX = event.clientX - viewportRect.left;
                const mouseY = event.clientY - viewportRect.top;
                mapPanX = mouseX - (mouseX - mapPanX) * (mapZoom / prevZoom);
                mapPanY = mouseY - (mouseY - mapPanY) * (mapZoom / prevZoom);
            } else {
                const viewport = document.getElementById('mapViewport');
                const centerX = viewport.clientWidth / 2;
                const centerY = viewport.clientHeight / 2;
                mapPanX = centerX - (centerX - mapPanX) * (mapZoom / prevZoom);
                mapPanY = centerY - (centerY - mapPanY) * (mapZoom / prevZoom);
            }

            clampMapBounds();
            applyMapTransform();
        }

        function resetMapZoom() {
            mapZoom = 1.0;
            mapPanX = 0;
            mapPanY = 0;
            const zoomGroup = document.getElementById('cabaZoomGroup');
            if (zoomGroup) {
                zoomGroup.style.transition = 'transform 0.4s ease';
                applyMapTransform();
                setTimeout(() => { zoomGroup.style.transition = 'none'; }, 420);
            } else {
                applyMapTransform();
            }
        }

        function applyMapTransform() {
            const zoomGroup = document.getElementById('cabaZoomGroup');
            const zoomDisplay = document.getElementById('zoomLevelDisplay');
            if (zoomGroup) {
                zoomGroup.setAttribute('transform', `translate(${mapPanX}, ${mapPanY}) scale(${mapZoom})`);
            }
            if (zoomDisplay) {
                zoomDisplay.innerText = `${Math.round(mapZoom * 100)}%`;
            }
        }

        function showArtisanTooltip(e, bName) {
            if (isPanning) return;
            const tooltip = document.getElementById('mapTooltip');
            const viewport = document.getElementById('mapViewport').getBoundingClientRect();
            
            const nList = MARKET_ANALYTICS.neighborhoods || [];
            let mData = nList.find(x => normalizeName(x.name) === normalizeName(bName));
            if (!mData) {
                mData = nList.find(x => {
                    const mapped = SUBZONE_TO_BARRIO[normalizeName(x.name)];
                    return mapped && normalizeName(mapped) === normalizeName(bName);
                });
            }

            const count = mData ? mData.count : 0;
            const avgSqm = mData && mData.avg_usd_m2 > 0 ? `USD ${mData.avg_usd_m2.toLocaleString('es-AR')}` : 'Sin avisos activos';
            const bench = mData ? `USD ${mData.benchmark_usd_m2.toLocaleString('es-AR')}` : 'Consultar';
            const disc = mData && mData.avg_discount_pct > 0 ? `+${mData.avg_discount_pct}%` : 'En línea';
            const views = mData && mData.avg_views ? mData.avg_views.toLocaleString('es-AR') : '1.000';
            const demand = mData ? mData.demand_level : '🟢 Alta Demanda';
            const exp = mData && mData.count > 0 ? mData.avg_expenses_formatted : 'No informadas';

            tooltip.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #334155; padding-bottom:6px; margin-bottom:8px;">
                    <strong style="font-size:15px; color:#fff;">${bName}</strong>
                    <span style="font-size:11px; background:#38bdf8; color:#0f172a; font-weight:800; padding:2px 7px; border-radius:4px;">
                        ${count} ${count === 1 ? 'aviso' : 'avisos'}
                    </span>
                </div>
                <div style="font-size:12px; line-height:1.6; color:#94a3b8;">
                    <div>📐 USD/m² Cartera: <strong style="color:#10b981;">${avgSqm}</strong></div>
                    <div>🏛️ Benchmark Zonal: <span style="color:#f8fafc;">${bench}/m²</span></div>
                    <div>🏷️ Descuento Medio: <strong style="color:#10b981;">${disc}</strong></div>
                    <div>💵 Expensas Promedio: <span style="color:#f8fafc;">${exp}</span></div>
                    <div>👁️ Vistas Promedio: <strong style="color:#38bdf8;">${views}</strong></div>
                    <div>🔥 Demanda Comercial: <strong style="color:#f8fafc;">${demand}</strong></div>
                </div>
                <div style="margin-top:10px; font-size:11px; color:#38bdf8; text-align:right; font-weight:700;">
                    🎯 Clic para centrar el plano en ${bName}
                </div>
            `;

            tooltip.style.display = 'block';
            let left = e.clientX - viewport.left + 15;
            let top = e.clientY - viewport.top + 15;

            if (left + 230 > viewport.width) left = left - 250;
            if (top + 200 > viewport.height) top = top - 180;

            tooltip.style.left = `${left}px`;
            tooltip.style.top = `${top}px`;
        }

        function hideArtisanTooltip() {
            const tooltip = document.getElementById('mapTooltip');
            if (tooltip) tooltip.style.display = 'none';
        }

        function centerOnBarrio(bName) {
            if (didPanMove) return;
            const data = CABA_SVG_DATA[bName];
            if (!data || !data.center) return;

            if (mapZoom < 1.45) {
                mapZoom = 1.45;
            }

            const cx = data.center[0];
            const cy = data.center[1];

            mapPanX = 460 - (cx * mapZoom);
            mapPanY = 410 - (cy * mapZoom);

            clampMapBounds();

            const zoomGroup = document.getElementById('cabaZoomGroup');
            if (zoomGroup) {
                zoomGroup.style.transition = 'transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)';
                applyMapTransform();
                setTimeout(() => {
                    zoomGroup.style.transition = 'none';
                }, 520);
            } else {
                applyMapTransform();
            }

            const viewport = document.getElementById('mapViewport');
            const rect = viewport.getBoundingClientRect();
            const fakeEvent = {
                clientX: rect.left + rect.width / 2,
                clientY: rect.top + rect.height / 2 - 40
            };
            showArtisanTooltip(fakeEvent, bName);
        }

        // ==================== BARRIO COMPARATOR (VS LIGERO DE BAJA CARGA COGNITIVA) ====================
        function initBarriosVS() {
            if (!MARKET_ANALYTICS || !MARKET_ANALYTICS.neighborhoods) return;
            const neighborhoods = [...MARKET_ANALYTICS.neighborhoods].sort((a, b) => a.name.localeCompare(b.name));

            const sel1 = document.getElementById('vsBarrio1');
            const sel2 = document.getElementById('vsBarrio2');
            const sel3 = document.getElementById('vsBarrio3');
            if (!sel1 || !sel2 || !sel3) return;

            sel1.innerHTML = '';
            sel2.innerHTML = '';
            sel3.innerHTML = '<option value="">-- Ninguno (Comparar 2) --</option>';

            neighborhoods.forEach(b => {
                const countBadge = b.count > 0 ? ` (${b.count} avisos)` : '';
                sel1.add(new Option(`${b.name}${countBadge}`, b.name));
                sel2.add(new Option(`${b.name}${countBadge}`, b.name));
                sel3.add(new Option(`${b.name}${countBadge}`, b.name));
            });

            // Establecer barrios reconocidos y representativos por defecto
            const hasPalermo = neighborhoods.some(b => b.name === 'Palermo');
            const hasCaballito = neighborhoods.some(b => b.name === 'Caballito');
            const hasRecoleta = neighborhoods.some(b => b.name === 'Recoleta');

            sel1.value = hasPalermo ? 'Palermo' : (neighborhoods[0]?.name || '');
            sel2.value = hasCaballito ? 'Caballito' : (neighborhoods[1]?.name || '');
            sel3.value = hasRecoleta ? 'Recoleta' : '';

            renderBarriosVS();
        }

        function toggleVsDetails() {
            vsDetailsExpanded = !vsDetailsExpanded;
            const drawer = document.getElementById('vsDetailsDrawer');
            const icon = document.getElementById('vsToggleIcon');
            const btnText = document.getElementById('vsToggleBtnText');
            if (drawer) drawer.style.display = vsDetailsExpanded ? 'block' : 'none';
            if (icon) icon.innerText = vsDetailsExpanded ? '▴' : '▾';
            if (btnText) btnText.innerText = vsDetailsExpanded ? 'Ocultar desglose detallado' : 'Ver desglose completo (+6 métricas)';
        }

        function renderBarriosVS() {
            if (!MARKET_ANALYTICS || !MARKET_ANALYTICS.neighborhoods) return;
            const neighborhoods = MARKET_ANALYTICS.neighborhoods;

            const name1 = document.getElementById('vsBarrio1')?.value;
            const name2 = document.getElementById('vsBarrio2')?.value;
            const name3 = document.getElementById('vsBarrio3')?.value;

            const b1 = neighborhoods.find(b => b.name === name1) || neighborhoods[0];
            const b2 = neighborhoods.find(b => b.name === name2) || (neighborhoods.length > 1 ? neighborhoods[1] : null);
            const b3 = name3 ? neighborhoods.find(b => b.name === name3) : null;

            if (!b1 || !b2) return;

            const barrios = [b1, b2];
            if (b3) barrios.push(b3);

            const colors = ['#38bdf8', '#10b981', '#a855f7'];

            const container = document.getElementById('vsMatrixContainer');
            if (!container) return;

            // 1. Hero Cards Superiores (Limpias, sin sobrecarga)
            let heroCardsHtml = `
            <div style="display: grid; grid-template-columns: repeat(${barrios.length}, 1fr); gap: 12px; margin-bottom: 16px;">
                ${barrios.map((b, i) => `
                    <div style="background: rgba(15, 23, 42, 0.7); border: 1px solid ${colors[i]}; border-radius: 10px; padding: 12px 14px; text-align: center;">
                        <div style="font-size: 15px; font-weight: 800; color: ${colors[i]}; margin-bottom: 4px;">${b.name}</div>
                        <div style="font-size: 11px; color: ${b.count > 0 ? '#10b981' : 'var(--text-muted)'}; font-weight: 700; margin-bottom: 2px;">
                            ${b.count > 0 ? `🟢 ${b.count} ${b.count === 1 ? 'aviso activo' : 'avisos activos'}` : '⚪ Sin avisos < USD 80k'}
                        </div>
                        <div style="font-size: 11px; color: var(--text-secondary);">${b.demand_level}</div>
                    </div>
                `).join('')}
            </div>
            `;

            // 2. Tres métricas de decisión clave con barras visuales intuitivas
            const maxBench = Math.max(...barrios.map(b => b.benchmark_usd_m2 || 2000), 100);
            const maxViews = Math.max(...barrios.map(b => b.avg_views || 1000), 100);

            let keyMetricsHtml = `
            <div style="display: flex; flex-direction: column; gap: 12px; margin-bottom: 12px;">
                <!-- Métrica 1: Cotización m2 (Cartera vs Benchmark) -->
                <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--border-color); border-radius: 8px; padding: 10px 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px;">
                        <span>📐 Cotización USD / m² (Oportunidad vs Benchmark Zonal)</span>
                        <span class="info-tip">i<span class="info-tip-text">Compara el m² real de oportunidad detectado contra el valor histórico zonal del barrio.</span></span>
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(${barrios.length}, 1fr); gap: 10px;">
                        ${barrios.map((b, i) => {
                            const pct = Math.round((b.benchmark_usd_m2 / maxBench) * 100);
                            const sqmDisp = b.count > 0 ? `USD ${b.avg_usd_m2.toLocaleString('es-AR')}` : `Benchmark USD ${b.benchmark_usd_m2.toLocaleString('es-AR')}`;
                            return `
                            <div>
                                <div style="display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 3px;">
                                    <span style="color: ${colors[i]}; font-weight: 700;">${b.name}</span>
                                    <span style="color: #fff; font-weight: 800;">${sqmDisp}</span>
                                </div>
                                <div style="height: 6px; background: #0f172a; border-radius: 3px; overflow: hidden;">
                                    <div style="height: 100%; width: ${pct}%; background: ${colors[i]}; border-radius: 3px;"></div>
                                </div>
                            </div>
                            `;
                        }).join('')}
                    </div>
                </div>

                <!-- Métrica 2: Descuento Zonal Promedio -->
                <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--border-color); border-radius: 8px; padding: 10px 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px;">
                        <span>🏷️ Descuento Zonal Medio</span>
                        <span class="info-tip">i<span class="info-tip-text">Rebaja media porcentual obtenida en las unidades activas frente a la media del barrio.</span></span>
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(${barrios.length}, 1fr); gap: 10px;">
                        ${barrios.map((b, i) => `
                            <div style="text-align: center; background: #0f172a; border: 1px solid var(--border-color); border-radius: 6px; padding: 6px 8px;">
                                <div style="font-size: 11px; color: ${colors[i]}; font-weight: 700;">${b.name}</div>
                                <div style="font-size: 15px; font-weight: 800; color: ${b.avg_discount_pct > 0 ? '#10b981' : 'var(--text-muted)'};">
                                    ${b.avg_discount_pct > 0 ? `+${b.avg_discount_pct}%` : 'En línea'}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>

                <!-- Métrica 3: Demanda Comercial y Tráfico -->
                <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--border-color); border-radius: 8px; padding: 10px 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px;">
                        <span>👁️ Interés & Tráfico Mensual de Búsqueda</span>
                        <span class="info-tip">i<span class="info-tip-text">Cantidad promedio de interesados y visitas por aviso en la zona en los últimos 30 días.</span></span>
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(${barrios.length}, 1fr); gap: 10px;">
                        ${barrios.map((b, i) => {
                            const pct = Math.round((b.avg_views / maxViews) * 100);
                            return `
                            <div>
                                <div style="display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 3px;">
                                    <span style="color: ${colors[i]}; font-weight: 700;">${b.name}</span>
                                    <span style="color: #38bdf8; font-weight: 800;">${b.avg_views_formatted} visitas</span>
                                </div>
                                <div style="height: 6px; background: #0f172a; border-radius: 3px; overflow: hidden;">
                                    <div style="height: 100%; width: ${pct}%; background: ${colors[i]}; border-radius: 3px;"></div>
                                </div>
                            </div>
                            `;
                        }).join('')}
                    </div>
                </div>
            </div>
            `;

            // 3. Desplegable para desglose secundario (+6 métricas)
            const secondaryRows = [
                {
                    label: '💲 Ticket Mínimo de Entrada',
                    format: b => b.min_price > 0 ? `USD ${b.min_price.toLocaleString('es-AR')}` : 'Sin oferta'
                },
                {
                    label: '🏛️ Benchmark Zonal Histórico',
                    format: b => `USD ${b.benchmark_usd_m2?.toLocaleString('es-AR')}/m²`
                },
                {
                    label: '💵 Expensas Promedio',
                    format: b => b.avg_expenses_formatted
                },
                {
                    label: '🔥 Super Oportunidades (>25% off)',
                    format: b => `${b.super_deals_count} unidades`
                },
                {
                    label: '⚡ Score de Liquidez / Reventa',
                    format: b => `${b.liquidity_score || 50}/100`
                }
            ];

            let drawerHtml = `
            <div style="text-align: center; margin-top: 10px;">
                <button class="btn" onclick="toggleVsDetails()" style="display: inline-flex; align-items: center; gap: 6px; font-size: 12px; background: #0f172a; border: 1px solid var(--border-color); color: var(--accent-primary);">
                    <span id="vsToggleBtnText">${vsDetailsExpanded ? 'Ocultar desglose detallado' : 'Ver desglose completo (+6 métricas)'}</span>
                    <span id="vsToggleIcon">${vsDetailsExpanded ? '▴' : '▾'}</span>
                </button>
            </div>
            <div id="vsDetailsDrawer" style="display: ${vsDetailsExpanded ? 'block' : 'none'}; margin-top: 14px; overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                    <thead>
                        <tr style="border-bottom: 2px solid var(--border-color);">
                            <th style="padding: 8px 10px; color: var(--text-muted); text-align: left; background: transparent; font-size: 11px;">MÉTRICA COMPLEMENTARIA</th>
                            ${barrios.map((b, i) => `
                                <th style="padding: 8px 10px; text-align: center; background: transparent; font-size: 12px; font-weight: 800; color: ${colors[i]};">
                                    ${b.name}
                                </th>
                            `).join('')}
                        </tr>
                    </thead>
                    <tbody>
                        ${secondaryRows.map((r, idx) => `
                            <tr style="background: ${idx % 2 === 0 ? 'rgba(255,255,255,0.02)' : 'transparent'}; border-bottom: 1px solid rgba(255,255,255,0.05);">
                                <td style="padding: 8px 10px; color: var(--text-secondary); font-weight: 600;">${r.label}</td>
                                ${barrios.map(b => `
                                    <td style="padding: 8px 10px; text-align: center; color: #fff; font-weight: 600;">
                                        ${r.format(b)}
                                    </td>
                                `).join('')}
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
            `;

            container.innerHTML = heroCardsHtml + keyMetricsHtml + drawerHtml;
        }

        // ==================== SORTABLE RANKING TABLE ====================
        function sortRankingTable(col) {
            if (rankingSortCol === col) {
                rankingSortAsc = !rankingSortAsc;
            } else {
                rankingSortCol = col;
                rankingSortAsc = col === 'name' ? true : false;
            }

            document.querySelectorAll('.sortable-th').forEach(th => th.classList.remove('active-sort'));
            document.querySelectorAll('.sort-icon').forEach(icon => icon.innerText = '⇅');

            const activeIcon = document.getElementById(`sortIcon_${col}`);
            if (activeIcon) {
                activeIcon.parentElement.classList.add('active-sort');
                activeIcon.innerText = rankingSortAsc ? '▲' : '▼';
            }

            renderRankingTable();
        }

        function renderRankingTable() {
            if (!MARKET_ANALYTICS || !MARKET_ANALYTICS.neighborhoods) return;
            const neighborhoods = [...MARKET_ANALYTICS.neighborhoods];

            neighborhoods.sort((a, b) => {
                let valA = a[rankingSortCol];
                let valB = b[rankingSortCol];

                if (typeof valA === 'string') {
                    valA = valA.toLowerCase();
                    valB = valB.toLowerCase();
                    return rankingSortAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
                } else {
                    valA = valA || 0;
                    valB = valB || 0;
                    return rankingSortAsc ? valA - valB : valB - valA;
                }
            });

            const heatmapTbody = document.getElementById('heatmapTableBody');
            heatmapTbody.innerHTML = neighborhoods.map(b => {
                const scoreColor = (b.liquidity_score || b.opportunity_density_score) > 70 ? 'var(--accent-flame)' : ((b.liquidity_score || b.opportunity_density_score) > 40 ? 'var(--accent-green)' : 'var(--accent-primary)');
                
                let countBadge = `<span class="badge badge-date">${b.count} avisos</span>`;
                let avgSqmText = `USD ${b.avg_usd_m2?.toLocaleString('es-AR')}`;
                let discountText = `${b.avg_discount_pct > 0 ? '+' : ''}${b.avg_discount_pct}%`;
                let minPriceText = `USD ${b.min_price?.toLocaleString('es-AR')}`;

                if (b.count === 0) {
                    countBadge = `<span class="badge" style="background:rgba(100,116,139,0.25); color:var(--text-muted); font-size:10px;">0 avisos</span>`;
                    avgSqmText = `<span style="color:var(--text-muted); font-size:11px;">Sin oferta</span>`;
                    discountText = `<span style="color:var(--text-muted); font-size:11px;">-</span>`;
                    minPriceText = `<span style="color:var(--text-muted); font-size:11px;">-</span>`;
                }

                return `
                <tr>
                    <td><strong>${b.name}</strong></td>
                    <td style="text-align: center;">${countBadge}</td>
                    <td style="color:${b.count > 0 ? 'var(--accent-green)' : 'var(--text-muted)'}; font-weight:700;">${avgSqmText}</td>
                    <td style="color:var(--text-muted);">USD ${b.benchmark_usd_m2?.toLocaleString('es-AR')}</td>
                    <td style="font-weight:700; color:${b.avg_discount_pct > 0 ? 'var(--accent-green)' : 'var(--text-muted)'};">
                        ${discountText}
                    </td>
                    <td>
                        <strong style="color:var(--accent-primary);">👁️ ${b.avg_views_formatted}</strong><br>
                        <small style="color:var(--text-muted); font-size:11px;">${b.demand_level}</small>
                    </td>
                    <td>${minPriceText}</td>
                    <td>${b.count > 0 ? b.avg_expenses_formatted : '-'}</td>
                    <td style="text-align: center;"><strong>${b.super_deals_count}</strong></td>
                    <td style="min-width:130px;">
                        <div style="display:flex; justify-content:space-between; font-size:11px; margin-bottom:2px;">
                            <span>Liquidez</span>
                            <span style="font-weight:700; color:${scoreColor}">${b.liquidity_score || b.opportunity_density_score}/100</span>
                        </div>
                        <div class="heatmap-bar-container">
                            <div class="heatmap-bar" style="width:${b.liquidity_score || b.opportunity_density_score}%; background:${scoreColor};"></div>
                        </div>
                    </td>
                </tr>
                `;
            }).join('');
        }

        function renderAnalytics() {
            if (!MARKET_ANALYTICS) return;
            const macro = MARKET_ANALYTICS.macro || {};

            document.getElementById('macroAvgSqm').innerText = `USD ${macro.avg_usd_m2?.toLocaleString('es-AR') || 0}`;
            document.getElementById('macroMedianPrice').innerText = `USD ${macro.median_price?.toLocaleString('es-AR') || 0}`;
            document.getElementById('macroAvgDiscount').innerText = `${macro.avg_discount_pct || 0}%`;
            document.getElementById('macroAvgM2').innerText = `${macro.avg_m2_size || 0} m²`;

            // Render Insights
            const insightsContainer = document.getElementById('insightsList');
            const insights = MARKET_ANALYTICS.insights || [];
            insightsContainer.innerHTML = insights.map(item => `
                <div class="insight-card">
                    <div class="insight-header">
                        <span class="insight-icon">${item.icon}</span>
                        <span class="insight-category">${item.category}</span>
                    </div>
                    <div class="insight-title">${item.title}</div>
                    <div class="insight-desc">${item.desc}</div>
                </div>
            `).join('');

            // Render Typology Cards with tooltips
            const typContainer = document.getElementById('typologyGrid');
            const typologies = MARKET_ANALYTICS.typologies || {};
            typContainer.innerHTML = Object.values(typologies).map(t => `
                <div class="typology-card">
                    <div class="typology-title">
                        <span>${t.label}</span>
                        <span class="brand-badge">${t.count} unidades</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">
                            <span>Vistas Promedio por Aviso:</span>
                            <span class="info-tip">i<span class="info-tip-text">Promedio de interesados que consultan avisos de esta tipología.</span></span>
                        </span>
                        <span class="typology-stat-val" style="color:var(--accent-primary)">👁️ ${t.avg_views_formatted}</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">
                            <span>Participación en Consultas:</span>
                            <span class="info-tip">i<span class="info-tip-text">Porcentaje del total de búsquedas y contactos que capta este formato.</span></span>
                        </span>
                        <span class="typology-stat-val" style="color:var(--accent-yellow)">📊 ${t.demand_share}</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">
                            <span>Velocidad de Absorción:</span>
                            <span class="info-tip">i<span class="info-tip-text">Rapidez estimada en que un aviso a buen precio de esta tipología es vendido o reservado.</span></span>
                        </span>
                        <span class="typology-stat-val" style="font-size:11px; color:#10b981;">${t.sales_speed}</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">Ticket de Entrada Mínimo:</span>
                        <span class="typology-stat-val" style="color:var(--accent-green)">USD ${t.min_price?.toLocaleString('es-AR')}</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">Precio Promedio:</span>
                        <span class="typology-stat-val">USD ${t.avg_price?.toLocaleString('es-AR')}</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">Valor Promedio USD/m²:</span>
                        <span class="typology-stat-val">USD ${t.avg_usd_m2?.toLocaleString('es-AR')}/m²</span>
                    </div>
                    <div class="typology-stat-row">
                        <span class="typology-stat-label">Superficie Promedio:</span>
                        <span class="typology-stat-val">${t.avg_m2} m²</span>
                    </div>
                </div>
            `).join('');

            renderRankingTable();
        }

        function initCharts() {
            if (!MARKET_ANALYTICS) return;

            initBarriosVS();

            // Doughnut Chart: Price Distribution (Clean, no text list below)
            const dist = MARKET_ANALYTICS.price_distribution || {};
            const distValues = Object.values(dist);
            const totalCount = distValues.reduce((acc, d) => acc + (d.count || 0), 0);

            const labels = distValues.map(d => {
                const pct = totalCount > 0 ? ((d.count / totalCount) * 100).toFixed(1) : 0;
                return `${d.label} (${pct}%)`;
            });
            const dataCounts = distValues.map(d => d.count);
            const bgColors = distValues.map(d => d.color);

            const ctxDist = document.getElementById('chartDistribution').getContext('2d');
            new Chart(ctxDist, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: dataCounts,
                        backgroundColor: bgColors,
                        borderWidth: 2,
                        borderColor: '#1e293b'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { 
                            position: 'bottom', 
                            labels: { 
                                color: '#f8fafc', 
                                font: { size: 12, family: 'Plus Jakarta Sans', weight: '600' },
                                boxWidth: 14,
                                padding: 12
                            } 
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    const val = context.raw || 0;
                                    const pct = totalCount > 0 ? ((val / totalCount) * 100).toFixed(1) : 0;
                                    return ` ${val} avisos (${pct}% de la cartera)`;
                                }
                            }
                        }
                    },
                    cutout: '66%'
                }
            });
        }

        function exportToCSV() {
            const data = filterData();
            if (data.length === 0) return alert('No hay datos para exportar.');

            const headers = ['ID', 'Barrio', 'Direccion', 'Precio_USD', 'USD_m2', 'M2_Tot', 'Ambientes', 'Dormitorios', 'Vistas_Estimadas', 'Expensas', 'Fecha_Deteccion', 'Dias_En_Cartera', 'Score_Oportunidad', 'Descuento_Pct', 'Contactada', 'Link'];
            const rows = data.map(p => {
                const isCont = contacted.includes(p.id) ? 'SI' : 'NO';
                return [
                    p.id,
                    `"${p.barrio}"`,
                    `"${(p.address || '').replace(/"/g, '""')}"`,
                    p.price_val,
                    p.usd_m2,
                    p.m2_tot || '',
                    p.ambientes || '',
                    p.dormitorios || '',
                    p.user_views || '',
                    `"${(p.expenses_raw || '').replace(/"/g, '""')}"`,
                    `"${p.first_seen_date || ''}"`,
                    p.days_ago ?? 0,
                    p.opportunity_score,
                    p.discount_pct,
                    `"${isCont}"`,
                    `"${p.link}"`
                ];
            });

            const csvContent = "data:text/csv;charset=utf-8," + [headers.join(','), ...rows.map(e => e.join(','))].join('\\n');
            const encodedUri = encodeURI(csvContent);
            const link = document.createElement('a');
            link.setAttribute('href', encodedUri);
            link.setAttribute('download', `zonaprop_cartera_caba_${new Date().toISOString().slice(0,10)}.csv`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }

        function exportToJSON() {
            const data = filterData().map(p => ({
                ...p,
                contactada: contacted.includes(p.id)
            }));
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(data, null, 2));
            const link = document.createElement('a');
            link.setAttribute('href', dataStr);
            link.setAttribute('download', `zonaprop_cartera_caba_${new Date().toISOString().slice(0,10)}.json`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }

        window.onload = init;
    </script>
</body>
</html>
"""

def generate_html_report(properties: List[Dict[str, Any]], market_analytics: Dict[str, Any], output_path: str) -> str:
    """
    Genera el archivo HTML inyectando la cartera de propiedades evaluadas, los analytics de mercado
    y el plano vectorial artesanal de los 48 barrios de CABA.
    Retorna la ruta absoluta del archivo generado.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    svg_json_path = os.path.join(base_dir, "barrios_svg.json")
    if os.path.exists(svg_json_path):
        with open(svg_json_path, "r", encoding="utf-8") as f:
            caba_svg_data = f.read()
    else:
        caba_svg_data = "{}"

    json_properties = json.dumps(properties, ensure_ascii=False)
    json_analytics = json.dumps(market_analytics, ensure_ascii=False)
    timestamp = datetime.now().isoformat()

    html_content = (
        HTML_TEMPLATE
        .replace("__DATA_PLACEHOLDER__", json_properties)
        .replace("__ANALYTICS_PLACEHOLDER__", json_analytics)
        .replace("__CABA_SVG_PLACEHOLDER__", caba_svg_data)
        .replace("__TIMESTAMP_PLACEHOLDER__", timestamp)
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_path
