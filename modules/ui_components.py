"""Reusable futuristic UI components and centralized styling for Quantum Random Lab.

All CSS lives here to avoid duplication across pages. Visual animations (3D coin
spin, 3D dice tumble, pulsing quantum orbitals) are strictly pure CSS/SVG
presentations of real Qiskit measurement results passed from ``app.py`` — no
randomness is ever generated on the frontend.
"""

from __future__ import annotations

from html import escape
from typing import Dict, Mapping, Optional

import streamlit as st

PAGE_ICONS: Dict[str, str] = {
    "Home Dashboard": "🏠",
    "Quantum Coin Flip": "🪙",
    "Quantum Random Bit Generator": "⚡",
    "Quantum Dice Simulator": "🎲",
    "Statistics Dashboard": "📊",
    "About Project": "🔬",
}

# Standard 3x3 pip positions for dice faces 1-6 (indices 0..8)
_DICE_PIPS: Dict[int, frozenset[int]] = {
    1: frozenset({4}),
    2: frozenset({0, 8}),
    3: frozenset({0, 4, 8}),
    4: frozenset({0, 2, 6, 8}),
    5: frozenset({0, 2, 4, 6, 8}),
    6: frozenset({0, 2, 3, 5, 6, 8}),
}

# Final cube rotation angles so each measured face rotates cleanly to the front
_DICE_FINAL_ROTATION: Dict[int, str] = {
    1: "rotateX(0deg) rotateY(0deg)",
    2: "rotateX(0deg) rotateY(180deg)",
    3: "rotateX(0deg) rotateY(-90deg)",
    4: "rotateX(0deg) rotateY(90deg)",
    5: "rotateX(-90deg) rotateY(0deg)",
    6: "rotateX(90deg) rotateY(0deg)",
}

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg-void: #040711;
    --bg-navy: #070C1E;
    --bg-card: rgba(12, 19, 42, 0.70);
    --bg-card-strong: rgba(13, 21, 48, 0.86);
    --accent-purple: #8B5CF6;
    --accent-violet: #A855F7;
    --accent-cyan: #22D3EE;
    --accent-blue: #38BDF8;
    --text-primary: #F1F5F9;
    --text-secondary: #CBD5E1;
    --text-muted: #94A3B8;
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-glow: rgba(139, 92, 246, 0.34);
    --border-cyan: rgba(34, 211, 238, 0.34);
    --font-sans: 'Space Grotesk', 'Segoe UI', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', 'Consolas', ui-monospace, monospace;
}

/* ---------- App Shell & Ambient Grid ---------- */
.stApp {
    font-family: var(--font-sans);
    color: var(--text-primary);
    background-color: var(--bg-void);
    background-image:
        radial-gradient(ellipse 60% 42% at 10% 0%, rgba(139, 92, 246, 0.22), transparent 62%),
        radial-gradient(ellipse 52% 38% at 92% 6%, rgba(34, 211, 238, 0.16), transparent 60%),
        radial-gradient(ellipse 46% 36% at 50% 100%, rgba(124, 58, 237, 0.12), transparent 65%),
        linear-gradient(rgba(34, 211, 238, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(139, 92, 246, 0.03) 1px, transparent 1px),
        linear-gradient(180deg, #040711 0%, #070C1E 52%, #050814 100%);
    background-size: auto, auto, auto, 44px 44px, 44px 44px, auto;
}

header[data-testid="stHeader"] {
    background: rgba(4, 7, 17, 0.65);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(139, 92, 246, 0.12);
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2.8rem;
    max-width: 1220px;
}

h1, h2, h3, h4, p, li, label, span {
    font-family: var(--font-sans);
}

code, pre {
    font-family: var(--font-mono) !important;
}

/* ---------- Collapsible Glass Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(6, 10, 26, 0.96) 0%, rgba(10, 15, 36, 0.95) 100%);
    border-right: 1px solid rgba(34, 211, 238, 0.18);
    box-shadow: 4px 0 32px rgba(0, 0, 0, 0.45);
}

section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.1rem;
}

.ql-brand {
    display: flex;
    align-items: center;
    gap: 0.72rem;
    padding: 0.55rem 0.65rem 0.95rem 0.65rem;
    border-bottom: 1px solid rgba(139, 92, 246, 0.24);
    margin-bottom: 1rem;
}
.ql-brand-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.22), rgba(139, 92, 246, 0.32));
    border: 1px solid rgba(34, 211, 238, 0.45);
    box-shadow: 0 0 18px rgba(34, 211, 238, 0.24);
}
.ql-brand-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.15;
    margin: 0;
}
.ql-brand-sub {
    font-size: 0.73rem;
    color: var(--accent-cyan);
    letter-spacing: 0.04em;
    margin: 0.15rem 0 0 0;
}

.ql-nav-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #64748B;
    padding: 0 0.45rem;
    margin: 0.25rem 0 0.45rem 0;
}

/* Transform st.radio inside sidebar into glowing pill navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    display: flex;
    flex-direction: column;
    gap: 0.32rem;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    position: relative;
    display: flex;
    align-items: center;
    width: 100%;
    padding: 0.62rem 0.85rem;
    margin: 0;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    cursor: pointer;
    transition: all 0.22s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
    font-size: 0.9rem;
    font-weight: 500;
    color: #94A3B8;
    margin: 0;
    transition: color 0.2s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(139, 92, 246, 0.12);
    border-color: rgba(139, 92, 246, 0.30);
    transform: translateX(3px);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover p {
    color: #F1F5F9;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked),
section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.18) 0%, rgba(139, 92, 246, 0.24) 100%);
    border: 1px solid rgba(34, 211, 238, 0.45);
    border-left: 3px solid var(--accent-cyan);
    box-shadow: 0 0 20px rgba(34, 211, 238, 0.14);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p,
section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p {
    color: #F8FAFC;
    font-weight: 600;
}

.ql-side-panel {
    margin-top: 1.1rem;
    padding: 0.85rem 0.95rem;
    border-radius: 12px;
    background: var(--bg-card);
    border: 1px solid rgba(139, 92, 246, 0.24);
    backdrop-filter: blur(12px);
}
.ql-side-panel-title {
    font-size: 0.69rem;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: var(--accent-purple);
    margin-bottom: 0.55rem;
}
.ql-side-stat {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.26rem 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
    border-bottom: 1px dashed rgba(148, 163, 184, 0.12);
}
.ql-side-stat:last-child {
    border-bottom: none;
}
.ql-side-stat .val {
    font-family: var(--font-mono);
    font-weight: 700;
    color: var(--accent-cyan);
}
.ql-status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.85);
    margin-right: 0.45rem;
    vertical-align: middle;
}
.ql-status-bar {
    margin-top: 0.7rem;
    font-size: 0.76rem;
    color: #94A3B8;
    padding: 0.45rem 0.65rem;
    border-radius: 8px;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.22);
}

/* ---------- Page Header ---------- */
.ql-header {
    padding-bottom: 0.9rem;
    margin-bottom: 1.4rem;
    border-bottom: 1px solid transparent;
    border-image: linear-gradient(90deg, rgba(34, 211, 238, 0.55), rgba(139, 92, 246, 0.45), transparent) 1;
}
.ql-eyebrow {
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent-cyan);
    margin-bottom: 0.3rem;
}
.ql-header h1 {
    font-size: 1.95rem;
    font-weight: 700;
    margin: 0 0 0.3rem 0;
    background: linear-gradient(90deg, #F8FAFC 0%, #BAE6FD 55%, #DDD6FE 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.ql-header p {
    color: var(--text-muted);
    font-size: 0.96rem;
    margin: 0;
    line-height: 1.5;
}

/* ---------- Hero Banner with Quantum SVG ---------- */
.ql-hero {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    padding: 2.2rem 2.4rem;
    margin-bottom: 1.5rem;
    border-radius: 20px;
    background:
        linear-gradient(135deg, rgba(12, 19, 44, 0.90) 0%, rgba(28, 18, 62, 0.86) 52%, rgba(8, 30, 56, 0.88) 100%);
    border: 1px solid rgba(139, 92, 246, 0.38);
    box-shadow:
        0 20px 50px rgba(0, 0, 0, 0.50),
        inset 0 1px 0 rgba(255, 255, 255, 0.08),
        0 0 36px rgba(139, 92, 246, 0.14);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
}
.ql-hero-content {
    flex: 1 1 62%;
    z-index: 2;
}
.ql-hero-visual {
    flex: 0 0 230px;
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 2;
}
.ql-pill-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.3rem 0.85rem;
    border-radius: 999px;
    background: rgba(34, 211, 238, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.42);
    color: #67E8F9;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 1rem;
    box-shadow: 0 0 14px rgba(34, 211, 238, 0.18);
}
.ql-hero-title {
    font-size: 2.35rem;
    font-weight: 700;
    line-height: 1.15;
    margin: 0 0 0.85rem 0;
    background: linear-gradient(95deg, #FFFFFF 0%, #67E8F9 52%, #C4B5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.ql-hero-desc {
    color: #CBD5E1;
    font-size: 1rem;
    line-height: 1.62;
    margin: 0 0 1.15rem 0;
    max-width: 650px;
}
.ql-hero-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.ql-mini-tag {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    color: #DDD6FE;
    padding: 0.25rem 0.65rem;
    border-radius: 6px;
    background: rgba(139, 92, 246, 0.16);
    border: 1px solid rgba(167, 139, 250, 0.30);
}

@keyframes ql-orbit {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
@keyframes ql-pulse {
    0%, 100% { opacity: 0.65; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.08); }
}
.ql-orbit-slow {
    transform-origin: 110px 110px;
    animation: ql-orbit 18s linear infinite;
}
.ql-orbit-rev {
    transform-origin: 110px 110px;
    animation: ql-orbit 12s linear infinite reverse;
}
.ql-core-pulse {
    transform-origin: 110px 110px;
    animation: ql-pulse 3.2s ease-in-out infinite;
}

/* ---------- Glass Cards & KPI Tiles ---------- */
.ql-glass-card {
    position: relative;
    background: var(--bg-card);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(139, 92, 246, 0.25);
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    height: 100%;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.05);
}
.ql-glass-card:hover {
    transform: translateY(-4px);
    border-color: rgba(34, 211, 238, 0.50);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.48), 0 0 24px rgba(34, 211, 238, 0.14);
}
.ql-glass-card.purple:hover {
    border-color: rgba(168, 85, 247, 0.55);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.48), 0 0 24px rgba(168, 85, 247, 0.18);
}
.ql-card-head {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 0.7rem;
}
.ql-card-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    background: rgba(34, 211, 238, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.34);
}
.ql-card-icon.purple {
    background: rgba(139, 92, 246, 0.16);
    border-color: rgba(168, 85, 247, 0.40);
}
.ql-card-eyebrow {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--accent-cyan);
    margin: 0;
}
.ql-card-eyebrow.purple { color: #C4B5FD; }
.ql-card-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0.05rem 0 0 0;
}
.ql-card-text {
    font-size: 0.9rem;
    line-height: 1.58;
    color: #94A3B8;
    margin: 0;
}

.ql-kpi {
    background: var(--bg-card);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-top: 2px solid var(--accent-cyan);
    border-radius: 14px;
    padding: 1.05rem 1.2rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.30);
}
.ql-kpi.purple { border-top-color: var(--accent-purple); }
.ql-kpi.blue { border-top-color: var(--accent-blue); }
.ql-kpi:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.42), 0 0 18px rgba(34, 211, 238, 0.12);
}
.ql-kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #94A3B8;
    margin-bottom: 0.35rem;
}
.ql-kpi-value {
    font-family: var(--font-mono);
    font-size: 1.75rem;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.15;
}
.ql-kpi-sub {
    font-size: 0.8rem;
    color: var(--accent-cyan);
    margin-top: 0.3rem;
    font-weight: 500;
}
.ql-kpi.purple .ql-kpi-sub { color: #C4B5FD; }

/* Native Streamlit metrics fallback polish */
div[data-testid="stMetric"] {
    background: var(--bg-card);
    border: 1px solid rgba(139, 92, 246, 0.24);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    backdrop-filter: blur(12px);
}
div[data-testid="stMetric"] label {
    color: #94A3B8 !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-family: var(--font-mono) !important;
    color: #F8FAFC !important;
}

/* ---------- Buttons & Inputs ---------- */
div.stButton > button[kind="primary"] {
    background: linear-gradient(95deg, #06B6D4 0%, #6366F1 52%, #8B5CF6 100%);
    border: 1px solid rgba(103, 232, 249, 0.45);
    color: #FFFFFF;
    font-weight: 600;
    letter-spacing: 0.02em;
    border-radius: 11px;
    padding: 0.62rem 1.35rem;
    box-shadow: 0 6px 22px rgba(99, 102, 241, 0.32);
    transition: all 0.22s ease;
}
div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(34, 211, 238, 0.34), 0 0 16px rgba(139, 92, 246, 0.42);
    border-color: #A5F3FC;
}
div.stButton > button[kind="secondary"] {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(139, 92, 246, 0.32);
    color: #E2E8F0;
    font-weight: 500;
    border-radius: 11px;
    transition: all 0.2s ease;
}
div.stButton > button[kind="secondary"]:hover {
    border-color: var(--accent-cyan);
    color: #FFFFFF;
    box-shadow: 0 0 16px rgba(34, 211, 238, 0.16);
}

/* Code block copy box glow */
div[data-testid="stCode"] pre {
    background: rgba(4, 9, 24, 0.92) !important;
    border: 1px solid rgba(34, 211, 238, 0.35) !important;
    border-radius: 12px !important;
    color: #67E8F9 !important;
    font-size: 1.04rem !important;
    letter-spacing: 0.08em;
    box-shadow: inset 0 0 18px rgba(34, 211, 238, 0.08);
}

/* DataFrames & Chart Images */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(139, 92, 246, 0.24);
}
div[data-testid="stImage"] img {
    border-radius: 14px;
    border: 1px solid rgba(34, 211, 238, 0.24);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.42);
}

/* ---------- 3D Interactive Quantum Coin Stage ---------- */
.ql-stage {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 2.2rem 1.5rem 1.8rem 1.5rem;
    margin: 1rem 0 1.4rem 0;
    border-radius: 20px;
    background:
        radial-gradient(circle at 50% 35%, rgba(139, 92, 246, 0.16), transparent 58%),
        linear-gradient(155deg, rgba(10, 16, 38, 0.92), rgba(16, 20, 48, 0.88));
    border: 1px solid rgba(139, 92, 246, 0.32);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.ql-stage.heads {
    background:
        radial-gradient(circle at 50% 35%, rgba(34, 211, 238, 0.20), transparent 58%),
        linear-gradient(155deg, rgba(8, 22, 46, 0.94), rgba(12, 19, 42, 0.90));
    border-color: rgba(34, 211, 238, 0.48);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45), 0 0 36px rgba(34, 211, 238, 0.16);
}
.ql-stage.tails {
    background:
        radial-gradient(circle at 50% 35%, rgba(168, 85, 247, 0.22), transparent 58%),
        linear-gradient(155deg, rgba(24, 14, 48, 0.94), rgba(12, 19, 42, 0.90));
    border-color: rgba(168, 85, 247, 0.48);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45), 0 0 36px rgba(168, 85, 247, 0.18);
}

.ql-coin-perspective {
    perspective: 1000px;
    width: 158px;
    height: 158px;
    margin-bottom: 1.2rem;
}
.ql-coin-3d {
    width: 100%;
    height: 100%;
    position: relative;
    transform-style: preserve-3d;
    transition: transform 0.6s ease;
}
.ql-coin-3d.rest-heads { transform: rotateY(0deg); }
.ql-coin-3d.rest-tails { transform: rotateY(180deg); }
.ql-coin-3d.rest-idle {
    animation: ql-coin-float 4.2s ease-in-out infinite;
}
@keyframes ql-coin-float {
    0%, 100% { transform: rotateY(-12deg) translateY(0px); }
    50% { transform: rotateY(12deg) translateY(-7px); }
}

.ql-coin-face {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 4px solid transparent;
}
.ql-coin-front {
    background:
        radial-gradient(circle at 32% 28%, rgba(165, 243, 252, 0.36), rgba(6, 182, 212, 0.16) 45%, rgba(8, 22, 48, 0.96) 100%);
    border-color: #22D3EE;
    box-shadow:
        0 0 30px rgba(34, 211, 238, 0.42),
        inset 0 0 22px rgba(34, 211, 238, 0.25);
}
.ql-coin-back {
    transform: rotateY(180deg);
    background:
        radial-gradient(circle at 32% 28%, rgba(233, 213, 255, 0.36), rgba(168, 85, 247, 0.18) 45%, rgba(28, 12, 54, 0.96) 100%);
    border-color: #A855F7;
    box-shadow:
        0 0 30px rgba(168, 85, 247, 0.44),
        inset 0 0 22px rgba(168, 85, 247, 0.26);
}
.ql-coin-ring {
    width: 126px;
    height: 126px;
    border-radius: 50%;
    border: 1px dashed rgba(255, 255, 255, 0.38);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.ql-coin-letter {
    font-size: 3.1rem;
    font-weight: 800;
    line-height: 1;
    color: #F8FAFC;
    text-shadow: 0 0 18px rgba(34, 211, 238, 0.75);
}
.ql-coin-back .ql-coin-letter {
    text-shadow: 0 0 18px rgba(168, 85, 247, 0.85);
}
.ql-coin-ket {
    font-family: var(--font-mono);
    font-size: 0.88rem;
    font-weight: 700;
    color: #BAE6FD;
    margin-top: 0.25rem;
}
.ql-coin-back .ql-coin-ket { color: #E9D5FF; }

.ql-result-heading {
    font-size: 2.3rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    margin: 0;
}
.ql-result-heading.heads { color: #67E8F9; text-shadow: 0 0 22px rgba(34, 211, 238, 0.45); }
.ql-result-heading.tails { color: #D8B4FE; text-shadow: 0 0 22px rgba(168, 85, 247, 0.48); }
.ql-result-heading.idle { color: #94A3B8; font-size: 1.55rem; }

.ql-result-meta {
    margin-top: 0.65rem;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.55rem;
}
.ql-meta-chip {
    font-family: var(--font-mono);
    font-size: 0.8rem;
    color: #E2E8F0;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.26);
}
.ql-meta-chip.cyan {
    color: #67E8F9;
    border-color: rgba(34, 211, 238, 0.40);
    background: rgba(34, 211, 238, 0.10);
}
.ql-meta-chip.purple {
    color: #DDD6FE;
    border-color: rgba(168, 85, 247, 0.42);
    background: rgba(168, 85, 247, 0.12);
}

/* ---------- 3D Interactive Quantum Dice Cube ---------- */
.ql-dice-scene {
    perspective: 900px;
    width: 120px;
    height: 120px;
    margin: 0.8rem 0 2rem 0;
}
.ql-cube {
    width: 120px;
    height: 120px;
    position: relative;
    transform-style: preserve-3d;
}
.ql-cube.idle-spin {
    animation: ql-cube-idle 14s linear infinite;
}
@keyframes ql-cube-idle {
    0% { transform: rotateX(-22deg) rotateY(24deg); }
    50% { transform: rotateX(22deg) rotateY(204deg); }
    100% { transform: rotateX(-22deg) rotateY(384deg); }
}

.ql-cube-face {
    position: absolute;
    width: 120px;
    height: 120px;
    border-radius: 18px;
    background: linear-gradient(145deg, rgba(16, 26, 58, 0.94), rgba(32, 18, 66, 0.92));
    border: 2px solid rgba(168, 85, 247, 0.65);
    box-shadow:
        inset 0 0 20px rgba(34, 211, 238, 0.18),
        0 0 18px rgba(139, 92, 246, 0.28);
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: repeat(3, 1fr);
    padding: 16px;
    box-sizing: border-box;
    align-items: center;
    justify-items: center;
}
.ql-face-1 { transform: rotateY(0deg) translateZ(60px); border-color: rgba(34, 211, 238, 0.72); }
.ql-face-2 { transform: rotateY(180deg) translateZ(60px); }
.ql-face-3 { transform: rotateY(90deg) translateZ(60px); }
.ql-face-4 { transform: rotateY(-90deg) translateZ(60px); }
.ql-face-5 { transform: rotateX(90deg) translateZ(60px); border-color: rgba(34, 211, 238, 0.65); }
.ql-face-6 { transform: rotateX(-90deg) translateZ(60px); }

.ql-pip {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #E0F2FE, #22D3EE 65%, #0284C7 100%);
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.85);
}
.ql-pip.empty {
    background: transparent;
    box-shadow: none;
}

/* ---------- Bit Matrix Visualizer ---------- */
.ql-bit-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 0.38rem;
    padding: 1rem;
    border-radius: 14px;
    background: rgba(6, 11, 28, 0.84);
    border: 1px solid rgba(139, 92, 246, 0.28);
    margin: 0.75rem 0 0.8rem 0;
}
.ql-bit-cell {
    width: 31px;
    height: 31px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: var(--font-mono);
    font-size: 0.9rem;
    font-weight: 700;
}
.ql-bit-cell.zero {
    color: #67E8F9;
    background: rgba(34, 211, 238, 0.14);
    border: 1px solid rgba(34, 211, 238, 0.42);
    box-shadow: 0 0 8px rgba(34, 211, 238, 0.16);
}
.ql-bit-cell.one {
    color: #E9D5FF;
    background: rgba(168, 85, 247, 0.20);
    border: 1px solid rgba(168, 85, 247, 0.48);
    box-shadow: 0 0 8px rgba(168, 85, 247, 0.20);
}

/* ---------- Tech Badges & Architecture List ---------- */
.ql-tech-pill {
    display: inline-block;
    padding: 0.38rem 0.9rem;
    margin: 0.22rem 0.36rem 0.22rem 0;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.14), rgba(139, 92, 246, 0.18));
    border: 1px solid rgba(34, 211, 238, 0.38);
    color: #E0F2FE;
    font-size: 0.84rem;
    font-weight: 600;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.ql-tech-pill:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 16px rgba(34, 211, 238, 0.28);
}

.ql-arch-item {
    display: flex;
    align-items: baseline;
    gap: 0.85rem;
    padding: 0.65rem 0.9rem;
    margin-bottom: 0.45rem;
    border-radius: 10px;
    background: rgba(12, 19, 42, 0.68);
    border: 1px solid rgba(139, 92, 246, 0.18);
}
.ql-arch-path {
    font-family: var(--font-mono);
    font-size: 0.84rem;
    color: var(--accent-cyan);
    font-weight: 600;
    min-width: 245px;
}
.ql-arch-desc {
    font-size: 0.88rem;
    color: #CBD5E1;
}

.ql-footer {
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(139, 92, 246, 0.18);
    text-align: center;
    font-size: 0.8rem;
    color: #64748B;
    letter-spacing: 0.03em;
}
.ql-footer span {
    color: var(--accent-cyan);
}
</style>
"""


def _render_html(markup: str) -> None:
    """Render HTML cleanly without accidental Markdown code-block escaping."""
    compact = "".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def inject_global_styles() -> None:
    """Inject the centralized Quantum Random Lab stylesheet once per run."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def render_page_header(eyebrow: str, title: str, subtitle: str) -> None:
    """Render a consistent futuristic page header."""
    _render_html(
        f"""
        <div class="ql-header">
            <div class="ql-eyebrow">{escape(eyebrow)}</div>
            <h1>{escape(title)}</h1>
            <p>{escape(subtitle)}</p>
        </div>
        """
    )


def render_hero_banner() -> None:
    """Render the Home Dashboard hero with an animated quantum orbital SVG."""
    quantum_svg = """
    <svg viewBox="0 0 220 220" width="210" height="210" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#67E8F9" stop-opacity="0.95"/>
                <stop offset="45%" stop-color="#8B5CF6" stop-opacity="0.55"/>
                <stop offset="100%" stop-color="#050814" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="ringGradA" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#22D3EE"/>
                <stop offset="100%" stop-color="#8B5CF6"/>
            </linearGradient>
            <linearGradient id="ringGradB" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#A855F7"/>
                <stop offset="100%" stop-color="#38BDF8"/>
            </linearGradient>
        </defs>
        <circle cx="110" cy="110" r="95" fill="none" stroke="rgba(34,211,238,0.16)" stroke-dasharray="4 6"/>
        <circle cx="110" cy="110" r="52" fill="url(#coreGlow)" class="ql-core-pulse"/>
        <g class="ql-orbit-slow">
            <ellipse cx="110" cy="110" rx="84" ry="30" fill="none" stroke="url(#ringGradA)" stroke-width="2" transform="rotate(-24 110 110)"/>
            <circle cx="192" cy="100" r="5" fill="#22D3EE"/>
        </g>
        <g class="ql-orbit-rev">
            <ellipse cx="110" cy="110" rx="84" ry="30" fill="none" stroke="url(#ringGradB)" stroke-width="2" transform="rotate(36 110 110)"/>
            <circle cx="34" cy="126" r="5" fill="#A855F7"/>
        </g>
        <ellipse cx="110" cy="110" rx="84" ry="30" fill="none" stroke="rgba(148,163,184,0.32)" stroke-width="1.3" transform="rotate(90 110 110)"/>
        <circle cx="110" cy="110" r="17" fill="#0B1126" stroke="#22D3EE" stroke-width="2"/>
        <text x="110" y="116" text-anchor="middle" fill="#F8FAFC" font-family="JetBrains Mono, monospace" font-size="14" font-weight="700">|ψ⟩</text>
    </svg>
    """
    _render_html(
        f"""
        <div class="ql-hero">
            <div class="ql-hero-content">
                <div class="ql-pill-badge">⚡ Qiskit 2.x • Local AerSimulator Engine</div>
                <h1 class="ql-hero-title">Quantum Random Lab</h1>
                <p class="ql-hero-desc">
                    An interactive quantum-computing workspace that generates true simulated randomness
                    from superposition and projective measurement. Every coin flip, binary key, and
                    unbiased dice roll runs a real Qiskit circuit — zero pseudorandom generators.
                </p>
                <div class="ql-hero-tags">
                    <span class="ql-mini-tag">H|0⟩ = (|0⟩+|1⟩)/√2</span>
                    <span class="ql-mini-tag">1–64 Qubits</span>
                    <span class="ql-mini-tag">Unbiased Rejection Sampling</span>
                    <span class="ql-mini-tag">Live Analytics</span>
                </div>
            </div>
            <div class="ql-hero-visual">{quantum_svg}</div>
        </div>
        """
    )


def render_kpi_card(label: str, value: str | int, sub: str = "", accent: str = "cyan") -> None:
    """Render a sleek glassmorphic KPI card."""
    accent_cls = accent if accent in ("cyan", "purple", "blue") else "cyan"
    sub_html = f'<div class="ql-kpi-sub">{escape(sub)}</div>' if sub else ""
    _render_html(
        f"""
        <div class="ql-kpi {accent_cls}">
            <div class="ql-kpi-label">{escape(label)}</div>
            <div class="ql-kpi-value">{escape(str(value))}</div>
            {sub_html}
        </div>
        """
    )


def render_feature_card(
    icon: str,
    eyebrow: str,
    title: str,
    description: str,
    accent: str = "cyan",
) -> None:
    """Render a glassmorphism preview or conceptual card with hover glow."""
    cls = "purple" if accent == "purple" else ""
    _render_html(
        f"""
        <div class="ql-glass-card {cls}">
            <div class="ql-card-head">
                <div class="ql-card-icon {cls}">{icon}</div>
                <div>
                    <p class="ql-card-eyebrow {cls}">{escape(eyebrow)}</p>
                    <h3 class="ql-card-title">{escape(title)}</h3>
                </div>
            </div>
            <p class="ql-card-text">{escape(description)}</p>
        </div>
        """
    )


def render_coin_stage(latest: Optional[Mapping[str, object]], animate: bool = False) -> None:
    """Render the interactive 3D coin flip stage reflecting real Qiskit output."""
    if latest is None:
        stage_cls = ""
        coin_cls = "rest-idle"
        heading = '<p class="ql-result-heading idle">Awaiting Quantum Measurement</p>'
        meta = '<span class="ql-meta-chip">Click "Flip Coin" to collapse a qubit in superposition</span>'
    else:
        outcome = str(latest["outcome"])
        bit = str(latest["bit"])
        flip_num = latest["flip"]
        ts = str(latest["timestamp"])
        is_heads = outcome == "HEADS"
        stage_cls = "heads" if is_heads else "tails"
        chip_cls = "cyan" if is_heads else "purple"
        heading = f'<p class="ql-result-heading {stage_cls}">{escape(outcome)}</p>'
        meta = (
            f'<span class="ql-meta-chip {chip_cls}">Flip #{flip_num}</span>'
            f'<span class="ql-meta-chip {chip_cls}">Measured: |{escape(bit)}⟩</span>'
            f'<span class="ql-meta-chip">Shots: 1</span>'
            f'<span class="ql-meta-chip">{escape(ts)}</span>'
        )
        if animate:
            end_deg = 1080 if is_heads else 1260
            mid_deg = 900 if is_heads else 990
            anim_name = f"ql_coin_flip_{flip_num}"
            st.markdown(
                f"<style>@keyframes {anim_name} {{"
                f"0% {{ transform: rotateY(0deg) translateY(0px) scale(0.95); }}"
                f"35% {{ transform: rotateY(540deg) translateY(-28px) scale(1.06); }}"
                f"70% {{ transform: rotateY({mid_deg}deg) translateY(-8px) scale(1.02); }}"
                f"100% {{ transform: rotateY({end_deg}deg) translateY(0px) scale(1); }}"
                f"}}</style>",
                unsafe_allow_html=True,
            )
            coin_style = f' style="animation: {anim_name} 1.05s cubic-bezier(0.22, 1, 0.36, 1) forwards;"'
            coin_cls = ""
        else:
            coin_cls = "rest-heads" if is_heads else "rest-tails"
            coin_style = ""

    if latest is None:
        coin_style = ""

    _render_html(
        f"""
        <div class="ql-stage {stage_cls}">
            <div class="ql-coin-perspective">
                <div class="ql-coin-3d {coin_cls}"{coin_style}>
                    <div class="ql-coin-face ql-coin-front">
                        <div class="ql-coin-ring">
                            <span class="ql-coin-letter">H</span>
                            <span class="ql-coin-ket">|0⟩</span>
                        </div>
                    </div>
                    <div class="ql-coin-face ql-coin-back">
                        <div class="ql-coin-ring">
                            <span class="ql-coin-letter">T</span>
                            <span class="ql-coin-ket">|1⟩</span>
                        </div>
                    </div>
                </div>
            </div>
            {heading}
            <div class="ql-result-meta">{meta}</div>
        </div>
        """
    )


def _build_dice_face_html(face: int) -> str:
    """Build 3x3 glowing CSS pip markup for a single cube face (1-6)."""
    active_pips = _DICE_PIPS[face]
    pips = "".join(
        '<span class="ql-pip"></span>' if idx in active_pips else '<span class="ql-pip empty"></span>'
        for idx in range(9)
    )
    return f'<div class="ql-cube-face ql-face-{face}">{pips}</div>'


def render_dice_stage(latest: Optional[Mapping[str, object]], animate: bool = False) -> None:
    """Render the 3D-inspired quantum dice cube stage for real roll_dice() output."""
    faces_html = "".join(_build_dice_face_html(face) for face in range(1, 7))

    if latest is None:
        cube_html = f'<div class="ql-cube idle-spin">{faces_html}</div>'
        stage_cls = ""
        heading = '<p class="ql-result-heading idle">Awaiting 3-Qubit Roll</p>'
        meta = '<span class="ql-meta-chip">Rejection sampling discards 6 (|110⟩) and 7 (|111⟩)</span>'
    else:
        value = int(latest["value"])
        bits = str(latest["bits"])
        raw_val = int(latest["raw_value"])
        attempts = int(latest["attempts"])
        roll_num = latest["roll"]
        ts = str(latest["timestamp"])
        final_rot = _DICE_FINAL_ROTATION.get(value, "rotateX(0deg) rotateY(0deg)")
        stage_cls = "tails" if value % 2 == 0 else "heads"

        if animate:
            # Dynamic keyframe lands exactly on the real measured face
            anim_name = f"ql_tumble_{roll_num}"
            dynamic_css = (
                f"<style>@keyframes {anim_name} {{"
                f"0% {{ transform: rotateX(0deg) rotateY(0deg) scale(0.92); }}"
                f"40% {{ transform: rotateX(400deg) rotateY(320deg) scale(1.08); }}"
                f"75% {{ transform: rotateX(690deg) rotateY(650deg) scale(1.03); }}"
                f"100% {{ transform: {final_rot} scale(1); }}"
                f"}}</style>"
            )
            st.markdown(dynamic_css, unsafe_allow_html=True)
            cube_html = (
                f'<div class="ql-cube" style="animation: {anim_name} 1.05s '
                f'cubic-bezier(0.22, 1, 0.36, 1) forwards;">{faces_html}</div>'
            )
        else:
            cube_html = f'<div class="ql-cube" style="transform: {final_rot};">{faces_html}</div>'

        retry_chip = (
            f'<span class="ql-meta-chip purple">Rejected {attempts - 1} retry(s)</span>'
            if attempts > 1
            else '<span class="ql-meta-chip cyan">First-Try Accept</span>'
        )
        heading = f'<p class="ql-result-heading {stage_cls}">Dice {value}</p>'
        meta = (
            f'<span class="ql-meta-chip cyan">Roll #{roll_num}</span>'
            f'<span class="ql-meta-chip purple">|{escape(bits)}⟩ (int {raw_val})</span>'
            f'<span class="ql-meta-chip">Attempts: {attempts}</span>'
            f'{retry_chip}'
            f'<span class="ql-meta-chip">{escape(ts)}</span>'
        )

    _render_html(
        f"""
        <div class="ql-stage {stage_cls}">
            <div class="ql-dice-scene">{cube_html}</div>
            {heading}
            <div class="ql-result-meta">{meta}</div>
        </div>
        """
    )


def render_bit_matrix(bitstring: str) -> None:
    """Display generated quantum bits as a glowing grid of cyan (0) and purple (1) cells."""
    cells = "".join(
        f'<span class="ql-bit-cell {"zero" if ch == "0" else "one"}">{ch}</span>'
        for ch in bitstring
    )
    _render_html(f'<div class="ql-bit-grid">{cells}</div>')


def render_circuit_diagram_svg(kind: str = "coin") -> None:
    """Render crisp neon SVG schematics illustrating the project's quantum circuits."""
    if kind == "dice":
        svg = """
        <svg viewBox="0 0 430 155" width="100%" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="2" width="426" height="151" rx="12" fill="#060B1D" stroke="rgba(139,92,246,0.38)"/>
            <g stroke="#22D3EE" stroke-width="2">
                <line x1="65" y1="36" x2="365" y2="36"/>
                <line x1="65" y1="78" x2="365" y2="78"/>
                <line x1="65" y1="120" x2="365" y2="120"/>
            </g>
            <g font-family="JetBrains Mono, monospace" font-size="13" fill="#CBD5E1">
                <text x="18" y="41">q0 |0⟩</text>
                <text x="18" y="83">q1 |0⟩</text>
                <text x="18" y="125">q2 |0⟩</text>
            </g>
            <g>
                <rect x="125" y="18" width="38" height="36" rx="7" fill="#1E1B4B" stroke="#8B5CF6" stroke-width="2"/>
                <rect x="125" y="60" width="38" height="36" rx="7" fill="#1E1B4B" stroke="#8B5CF6" stroke-width="2"/>
                <rect x="125" y="102" width="38" height="36" rx="7" fill="#1E1B4B" stroke="#8B5CF6" stroke-width="2"/>
                <g font-family="JetBrains Mono, monospace" font-size="15" font-weight="700" fill="#F8FAFC" text-anchor="middle">
                    <text x="144" y="41">H</text><text x="144" y="83">H</text><text x="144" y="125">H</text>
                </g>
            </g>
            <g>
                <rect x="245" y="18" width="42" height="36" rx="7" fill="#082F49" stroke="#22D3EE" stroke-width="2"/>
                <rect x="245" y="60" width="42" height="36" rx="7" fill="#082F49" stroke="#22D3EE" stroke-width="2"/>
                <rect x="245" y="102" width="42" height="36" rx="7" fill="#082F49" stroke="#22D3EE" stroke-width="2"/>
                <g font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#67E8F9" text-anchor="middle">
                    <text x="266" y="41">M</text><text x="266" y="83">M</text><text x="266" y="125">M</text>
                </g>
            </g>
            <g font-family="JetBrains Mono, monospace" font-size="12" fill="#A78BFA">
                <text x="374" y="41">c0</text><text x="374" y="83">c1</text><text x="374" y="125">c2</text>
            </g>
        </svg>
        """
    else:
        svg = """
        <svg viewBox="0 0 430 96" width="100%" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="2" width="426" height="92" rx="12" fill="#060B1D" stroke="rgba(34,211,238,0.35)"/>
            <line x1="72" y1="38" x2="345" y2="38" stroke="#22D3EE" stroke-width="2"/>
            <line x1="258" y1="56" x2="258" y2="74" stroke="#A855F7" stroke-width="1.8" stroke-dasharray="3 2"/>
            <line x1="72" y1="74" x2="365" y2="74" stroke="#A855F7" stroke-width="2"/>
            <text x="18" y="43" font-family="JetBrains Mono, monospace" font-size="13" fill="#CBD5E1">q |0⟩</text>
            <text x="22" y="79" font-family="JetBrains Mono, monospace" font-size="13" fill="#94A3B8">c [0]</text>
            <rect x="132" y="19" width="42" height="38" rx="8" fill="#1E1B4B" stroke="#8B5CF6" stroke-width="2"/>
            <text x="153" y="43" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="16" font-weight="700" fill="#F8FAFC">H</text>
            <rect x="236" y="19" width="44" height="38" rx="8" fill="#082F49" stroke="#22D3EE" stroke-width="2"/>
            <text x="258" y="43" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="14" font-weight="700" fill="#67E8F9">M</text>
            <text x="355" y="42" font-family="JetBrains Mono, monospace" font-size="12" fill="#67E8F9">|0⟩/|1⟩</text>
            <text x="374" y="78" font-family="JetBrains Mono, monospace" font-size="12" fill="#C4B5FD">bit</text>
        </svg>
        """
    _render_html(f'<div style="margin: 0.7rem 0;">{svg}</div>')


def render_tech_badges(techs: list[str]) -> None:
    """Render glowing glass technology stack badges."""
    pills = "".join(f'<span class="ql-tech-pill">{escape(t)}</span>' for t in techs)
    _render_html(f'<div style="margin: 0.5rem 0 1.2rem 0;">{pills}</div>')


def render_architecture_list(items: list[tuple[str, str]]) -> None:
    """Render structured architecture module rows."""
    rows = "".join(
        f'<div class="ql-arch-item"><span class="ql-arch-path">{escape(path)}</span>'
        f'<span class="ql-arch-desc">{escape(desc)}</span></div>'
        for path, desc in items
    )
    _render_html(rows)


def render_sidebar_brand() -> None:
    """Render the Quantum Random Lab brand header inside the sidebar."""
    _render_html(
        """
        <div class="ql-brand">
            <div class="ql-brand-icon">⚛</div>
            <div>
                <p class="ql-brand-title">Quantum Random Lab</p>
                <p class="ql-brand-sub">Qiskit • AerSimulator</p>
            </div>
        </div>
        <div class="ql-nav-label">Workspace</div>
        """
    )


def render_sidebar_telemetry(total_flips: int, total_bits: int, total_rolls: int) -> None:
    """Render live session telemetry inside the sidebar."""
    _render_html(
        f"""
        <div class="ql-side-panel">
            <div class="ql-side-panel-title">Session Telemetry</div>
            <div class="ql-side-stat"><span>Coin Flips</span><span class="val">{total_flips}</span></div>
            <div class="ql-side-stat"><span>Quantum Bits</span><span class="val">{total_bits}</span></div>
            <div class="ql-side-stat"><span>Dice Rolls</span><span class="val">{total_rolls}</span></div>
        </div>
        <div class="ql-status-bar"><span class="ql-status-dot"></span>AerSimulator Ready</div>
        """
    )


def render_footer() -> None:
    """Render consistent footer across all pages."""
    _render_html(
        """
        <div class="ql-footer">
            <span>Quantum Random Lab</span> • Built with Qiskit, Qiskit Aer &amp; Streamlit • Genuine Simulated Quantum Randomness
        </div>
        """
    )
