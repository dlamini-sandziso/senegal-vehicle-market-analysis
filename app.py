import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Senegal Auto Market",
    page_icon="🇸🇳" ,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# SESSION STATE FOR WEBSITE ROUTING
# --------------------------------------------------
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"

def set_page(page_name: str):
    st.session_state.active_page = page_name

# --------------------------------------------------
# INTERACTIVE BACKGROUND CONSTELLATION (TINY DOTS + POINTER)
# --------------------------------------------------
components.html("""
<script>
(function() {
    const parentDoc = window.parent.document;
    if (parentDoc.getElementById('sn-auto-particle-canvas')) return;

    const canvas = parentDoc.createElement('canvas');
    canvas.id = 'sn-auto-particle-canvas';
    Object.assign(canvas.style, {
        position: 'fixed',
        top: '0',
        left: '0',
        width: '100vw',
        height: '100vh',
        pointerEvents: 'none',
        zIndex: '0'
    });
    parentDoc.body.appendChild(canvas);

    const ctx = canvas.getContext('2d');
    let width, height;
    const mouse = { x: -9999, y: -9999, radius: 130 };

    function resize() {
        width = canvas.width = window.parent.innerWidth;
        height = canvas.height = window.parent.innerHeight;
    }
    resize();
    window.parent.addEventListener('resize', resize);

    parentDoc.addEventListener('mousemove', (e) => {
        mouse.x = e.clientX;
        mouse.y = e.clientY;
    });
    parentDoc.addEventListener('mouseleave', () => {
        mouse.x = -9999;
        mouse.y = -9999;
    });

    const PARTICLE_COUNT = 110;
    const particles = [];
    const palette = ['rgba(29, 78, 216, 0.35)', 'rgba(14, 165, 233, 0.38)', 'rgba(30, 41, 59, 0.28)'];

    for (let i = 0; i < PARTICLE_COUNT; i++) {
        particles.push({
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.45,
            vy: (Math.random() - 0.5) * 0.45,
            size: Math.random() * 2.2 + 1.2,
            color: palette[i % palette.length]
        });
    }

    function animate() {
        ctx.clearRect(0, 0, width, height);

        for (let i = 0; i < particles.length; i++) {
            const p = particles[i];

            p.x += p.vx;
            p.y += p.vy;

            if (p.x < 0) p.x = width;
            if (p.x > width) p.x = 0;
            if (p.y < 0) p.y = height;
            if (p.y > height) p.y = 0;

            const dx = mouse.x - p.x;
            const dy = mouse.y - p.y;
            const dist = Math.sqrt(dx * dx + dy * dy);

            if (dist < mouse.radius) {
                const force = (mouse.radius - dist) / mouse.radius;
                p.x -= (dx / dist) * force * 1.4;
                p.y -= (dy / dist) * force * 1.4;

                ctx.beginPath();
                ctx.strokeStyle = `rgba(29, 78, 216, ${0.28 * force})`;
                ctx.lineWidth = 0.9;
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(mouse.x, mouse.y);
                ctx.stroke();
            }

            for (let j = i + 1; j < particles.length; j++) {
                const p2 = particles[j];
                const d2x = p.x - p2.x;
                const d2y = p.y - p2.y;
                const d2 = Math.sqrt(d2x * d2x + d2y * d2y);

                if (d2 < 115) {
                    ctx.beginPath();
                    ctx.strokeStyle = `rgba(14, 165, 233, ${0.14 * (1 - d2 / 115)})`;
                    ctx.lineWidth = 0.65;
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(p2.x, p2.y);
                    ctx.stroke();
                }
            }

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fillStyle = p.color;
            ctx.fill();
        }

        requestAnimationFrame(animate);
    }
    animate();
})();
</script>
""", height=0, width=0)

# --------------------------------------------------
# CUSTOM CSS: SN-AUTO NAVY/BLUE BUTTONS, FANCY PRICE SLIDER & MOBILE HEADER
# --------------------------------------------------
st.markdown("""
<style>
    /* Global Page Canvas */
    .stApp {
        background-color: #f8fafc;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Ensure content sits cleanly above the floating background canvas */
    .main .block-container {
        position: relative;
        z-index: 2;
        padding-top: 1.2rem;
        padding-bottom: 0rem;
        max-width: 1280px;
    }

    /* Hide default Streamlit chrome */
    header[data-testid="stHeader"] { display: none; }
    footer { display: none; }

    /* Smooth Page Entry Animation */
    @keyframes fadeSlideUp {
        0% {
            opacity: 0;
            transform: translateY(12px);
        }
        100% {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* Website Top Brand Bar */
    .navbar-brand-box {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 4px 0;
        transition: transform 0.2s ease;
    }
    .navbar-brand-box:hover {
        transform: translateX(2px);
    }
    .brand-logo {
        background: linear-gradient(135deg, #0f172a, #1e40af);
        color: white;
        font-weight: 800;
        font-size: 1.05rem;
        padding: 6px 12px;
        border-radius: 8px;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 10px rgba(30, 64, 175, 0.25);
        white-space: nowrap;
    }
    .brand-text {
        font-size: 1.15rem;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: -0.3px;
        white-space: nowrap;
    }
    .brand-sub {
        font-size: 0.72rem;
        color: #64748b;
        display: block;
        margin-top: -3px;
        white-space: nowrap;
    }

    /* --------------------------------------------------
       BUTTONS ALIGNED WITH SN-AUTO BRAND GRADIENT (NO RED!)
       -------------------------------------------------- */
    div.stButton > button,
    div.stDownloadButton > button,
    div.stLinkButton > a {
        border-radius: 9px !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }

    /* Primary Buttons -> Deep Slate-Navy to Royal Blue (Matches SN•AUTO badge) */
    div.stButton > button[kind="primary"],
    div.stDownloadButton > button[kind="primary"],
    div.stLinkButton > a[kind="primary"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%) !important;
        border: 1px solid #1e3a8a !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(30, 64, 175, 0.25) !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stDownloadButton > button[kind="primary"]:hover,
    div.stLinkButton > a[kind="primary"]:hover {
        background: linear-gradient(135deg, #1e293b 0%, #1d4ed8 100%) !important;
        border-color: #1d4ed8 !important;
        color: #ffffff !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(30, 64, 175, 0.35) !important;
    }

    /* Secondary Buttons -> Crisp White with SN-AUTO Slate/Blue Accent */
    div.stButton > button[kind="secondary"],
    div.stDownloadButton > button[kind="secondary"],
    div.stLinkButton > a[kind="secondary"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        color: #0f172a !important;
    }
    div.stButton > button[kind="secondary"]:hover,
    div.stDownloadButton > button[kind="secondary"]:hover,
    div.stLinkButton > a[kind="secondary"]:hover {
        border-color: #1e40af !important;
        color: #1e40af !important;
        background-color: #eff6ff !important;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(30, 64, 175, 0.12) !important;
    }

    div.stButton > button:active,
    div.stDownloadButton > button:active {
        transform: translateY(0px) scale(0.98) !important;
    }

    /* --------------------------------------------------
       FANCY PRICE RANGE SLIDER & FILTER BADGE
       -------------------------------------------------- */
    div[data-testid="stSlider"] {
        background: linear-gradient(145deg, #ffffff 0%, #f1f5f9 100%);
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 0.65rem 0.9rem 0.75rem 0.9rem;
        box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.8), 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div:nth-child(2) {
        background: linear-gradient(90deg, #0f172a 0%, #1e40af 55%, #0284c7 100%) !important;
        height: 6px !important;
        border-radius: 999px !important;
    }
    div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div:first-child {
        background-color: #cbd5e1 !important;
        height: 6px !important;
        border-radius: 999px !important;
    }
    div[data-testid="stSlider"] div[role="slider"] {
        background: linear-gradient(135deg, #0f172a, #1e40af) !important;
        border: 2.5px solid #ffffff !important;
        box-shadow: 0 2px 8px rgba(30, 64, 175, 0.45) !important;
        width: 18px !important;
        height: 18px !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }
    div[data-testid="stSlider"] div[role="slider"]:hover {
        transform: scale(1.18) !important;
        box-shadow: 0 0 0 5px rgba(30, 64, 175, 0.18) !important;
    }
    div[data-testid="stSlider"] div[data-testid="stThumbValue"] {
        color: #1e40af !important;
        font-weight: 700 !important;
        font-size: 0.76rem !important;
    }
    div[data-testid="stSlider"] div[data-testid="stTickBarMin"],
    div[data-testid="stSlider"] div[data-testid="stTickBarMax"] {
        color: #64748b !important;
        font-size: 0.72rem !important;
        font-weight: 600 !important;
    }

    /* Fancy Price Pill Readout Box */
    .price-range-pill {
        background: linear-gradient(135deg, #eff6ff 0%, #e0f2fe 100%);
        border: 1px solid #bfdbfe;
        border-left: 4px solid #1e40af;
        border-radius: 10px;
        padding: 0.55rem 0.9rem;
        margin-top: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.84rem;
        color: #0f172a;
    }
    .price-range-pill span.tag {
        background: linear-gradient(135deg, #0f172a, #1e40af);
        color: #ffffff;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.4px;
        text-transform: uppercase;
    }
    .price-range-pill strong {
        color: #1e40af;
        font-weight: 800;
    }

    /* Full-Width Hero Section (Landing Page) */
    .web-hero {
        background: linear-gradient(125deg, rgba(9, 13, 22, 0.96) 0%, rgba(30, 41, 59, 0.95) 50%, rgba(29, 78, 216, 0.92) 100%);
        border-radius: 20px;
        padding: 3.5rem 3.5rem;
        color: white;
        margin: 1rem 0 2rem 0;
        box-shadow: 0 20px 35px -10px rgba(15, 23, 42, 0.25);
        position: relative;
        overflow: hidden;
        animation: fadeSlideUp 0.5s ease-out;
    }
    .hero-pill {
        display: inline-block;
        background: rgba(59, 130, 246, 0.25);
        border: 1px solid rgba(147, 197, 253, 0.4);
        color: #93c5fd;
        padding: 0.3rem 0.9rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }
    .web-hero h1 {
        color: #ffffff;
        font-size: 2.75rem;
        font-weight: 800;
        line-height: 1.15;
        margin: 0 0 1rem 0;
        letter-spacing: -0.8px;
    }
    .web-hero p {
        color: #cbd5e1;
        font-size: 1.1rem;
        max-width: 680px;
        line-height: 1.6;
        margin: 0;
    }

    /* Glassmorphic Feature Cards */
    .feature-card {
        background: rgba(255, 255, 255, 0.88);
        backdrop-filter: blur(8px);
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.6rem;
        height: 100%;
        box-shadow: 0 4px 10px -1px rgba(0, 0, 0, 0.04);
        transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.25s ease, border-color 0.25s ease;
    }
    .feature-card:hover {
        transform: translateY(-6px);
        box-shadow: 0 16px 28px -6px rgba(29, 78, 216, 0.14);
        border-color: #93c5fd;
    }
    .feature-icon {
        font-size: 1.75rem;
        margin-bottom: 0.7rem;
        display: inline-block;
        transition: transform 0.25s ease;
    }
    .feature-card:hover .feature-icon {
        transform: scale(1.15) rotate(-4deg);
    }
    .feature-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.4rem;
    }
    .feature-desc {
        font-size: 0.9rem;
        color: #475569;
        line-height: 1.5;
    }

    /* Interactive Metric Cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(6px);
        border: 1px solid #e2e8f0;
        border-top: 3px solid #1e40af;
        padding: 1.15rem 1.3rem;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 22px rgba(29, 78, 216, 0.1);
        border-color: #93c5fd;
    }

    /* Section Headings */
    .page-header-box {
        margin: 1.2rem 0 1.5rem 0;
        padding-bottom: 0.8rem;
        border-bottom: 1px solid #e2e8f0;
        animation: fadeSlideUp 0.4s ease-out;
    }
    .page-header-box h2 {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0;
    }
    .page-header-box p {
        color: #64748b;
        font-size: 0.95rem;
        margin: 0.25rem 0 0 0;
    }

    /* Fancy Thank-You Appreciation Card */
    .thank-you-banner {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 55%, #e0f2fe 100%);
        border: 1px solid #6ee7b7;
        border-left: 5px solid #059669;
        border-radius: 16px;
        padding: 1.35rem 1.6rem;
        margin-top: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 10px 25px -5px rgba(5, 150, 105, 0.14);
        animation: fadeSlideUp 0.45s ease-out;
    }
    .thank-you-icon {
        background: linear-gradient(135deg, #059669, #0284c7);
        color: #ffffff;
        width: 44px;
        height: 44px;
        min-width: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.35rem;
        box-shadow: 0 6px 14px rgba(5, 150, 105, 0.25);
    }
    .thank-you-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: #064e3b;
        margin: 0 0 0.2rem 0;
    }
    .thank-you-text {
        font-size: 0.92rem;
        color: #065f46;
        margin: 0;
        line-height: 1.45;
    }

    /* Website Footer */
    .web-footer {
        background-color: rgba(15, 23, 42, 0.96);
        backdrop-filter: blur(8px);
        color: #94a3b8;
        padding: 2.2rem 2.5rem;
        border-radius: 16px 16px 0 0;
        margin-top: 3.5rem;
        font-size: 0.88rem;
    }
    .web-footer strong {
        color: #f8fafc;
    }

    /* --------------------------------------------------
       MOBILE RESPONSIVE HEADER & NAVIGATION FIX (<= 768px)
       -------------------------------------------------- */
    @media (max-width: 768px) {
        .main .block-container {
            padding-top: 0.65rem;
            padding-left: 0.85rem;
            padding-right: 0.85rem;
        }

        div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"]:first-of-type {
            flex-direction: row !important;
            flex-wrap: wrap !important;
            align-items: center !important;
            gap: 0.3rem !important;
        }

        div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:first-child {
            flex: 1 1 100% !important;
            min-width: 100% !important;
            margin-bottom: 0.25rem;
        }

        div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:not(:first-child) {
            flex: 1 1 15% !important;
            min-width: 0 !important;
            width: auto !important;
        }

        div[data-testid="stVerticalBlock"] > div[data-testid="stHorizontalBlock"]:first-of-type div.stButton > button {
            padding: 0.35rem 0.15rem !important;
            font-size: 0.68rem !important;
            min-height: 2.1rem !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
        }

        .web-hero {
            padding: 1.75rem 1.35rem;
            border-radius: 16px;
            margin: 0.6rem 0 1.2rem 0;
        }
        .web-hero h1 {
            font-size: 1.65rem;
        }
        .web-hero p {
            font-size: 0.95rem;
        }

        .thank-you-banner {
            flex-direction: column;
            align-items: flex-start;
            padding: 1.1rem 1.2rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATABASE CONNECTION & CACHED QUERIES
# --------------------------------------------------
DB_NAME = "senegal_vehicles.db"

ALLOWED_TABLES = [
    "dakar_auto_cleaned",
    "gaaraas_cleaned",
    "dakar_auto_raw",
    "gaaraas_raw"
]

def get_connection():
    return sqlite3.connect(DB_NAME)

@st.cache_data(ttl=600)
def load_data(table_name: str) -> pd.DataFrame:
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table name: {table_name}")
    with get_connection() as conn:
        return pd.read_sql_query(f'SELECT * FROM "{table_name}"', conn)

@st.cache_data(ttl=600)
def get_record_count(table_name: str) -> int:
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table name: {table_name}")
    with get_connection() as conn:
        count = pd.read_sql_query(
            f'SELECT COUNT(*) AS total FROM "{table_name}"', conn
        ).iloc[0, 0]
    return int(count)

# --------------------------------------------------
# WEBSITE TOP NAVIGATION BAR (WITH REFRESH BUTTON)
# --------------------------------------------------
nav_brand, nav_home, nav_dash, nav_raw, nav_sql, nav_eval, nav_refresh = st.columns([2.2, 0.95, 1.15, 1.05, 1.05, 1.05, 0.75])

with nav_brand:
    st.markdown("""
    <div class="navbar-brand-box">
        <div class="brand-logo">SN•AUTO</div>
        <div>
            <span class="brand-text">Senegal Auto </span>
            <span class="brand-sub">Market Data and Analytics</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

pages = [
    ("Home", nav_home, "Home"),
    ("Market Analytics", nav_dash, "Analytics"),
    ("Data Downloads", nav_raw, "Downloads"),
    ("SQL Warehouse", nav_sql, "Database"),
    ("Evaluation", nav_eval, "Feedback"),
]

for page_key, col, label in pages:
    with col:
        is_active = st.session_state.active_page == page_key
        if st.button(
            label,
            key=f"nav_{page_key}",
            type="primary" if is_active else "secondary",
            width="stretch"
        ):
            set_page(page_key)
            st.rerun()

with nav_refresh:
    if st.button("🔄", key="nav_refresh", help="Refresh cached database data", width="stretch"):
        st.cache_data.clear()
        st.rerun()

st.markdown("<hr style='margin: 0.6rem 0 1rem 0; border-color: #e2e8f0;'>", unsafe_allow_html=True)

# --------------------------------------------------
# PAGE 1: WEBSITE LANDING PAGE (HOME)
# --------------------------------------------------
if st.session_state.active_page == "Home":
    st.markdown("""
    <div class="web-hero">
        <div class="hero-pill">🇸🇳 Senegal Automotive Market Data Platform</div>
        <h1>Data-Driven Insights Into Senegal's Vehicle Marketplace</h1>
        <p>Explore real-time vehicle valuations, brand benchmarks, and structured datasets aggregated automatically from Dakar-Auto and Gaaraas.</p>
    </div>
    """, unsafe_allow_html=True)

    cta1, cta2, _ = st.columns([1.3, 1.3, 3.4])
    with cta1:
        if st.button("📊 Explore Market Dashboard", type="primary", width="stretch"):
            set_page("Market Analytics")
            st.rerun()
    with cta2:
        if st.button("📥 Download Raw Datasets", width="stretch"):
            set_page("Data Downloads")
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    dakar_clean = get_record_count("dakar_auto_cleaned")
    gaaraas_clean = get_record_count("gaaraas_cleaned")
    dakar_raw = get_record_count("dakar_auto_raw")
    gaaraas_raw = get_record_count("gaaraas_raw")
    total_clean = dakar_clean + gaaraas_clean
    total_raw = dakar_raw + gaaraas_raw
    yield_pct = (total_clean / total_raw * 100) if total_raw > 0 else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Verified Vehicle Listings", f"{total_clean:,}", delta=f"{yield_pct:.1f}% data retention")
    k2.metric("Total Raw Records Scraped", f"{total_raw:,}")
    k3.metric("Dakar-Auto Inventory", f"{dakar_clean:,}")
    k4.metric("Gaaraas Inventory", f"{gaaraas_clean:,}")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### Platform Capabilities")
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🕷️</div>
            <div class="feature-title">Automated Web Scraping</div>
            <div class="feature-desc">Selenium pipelines continuously capture vehicle listings, pricing, and specifications across major Senegalese auto portals.</div>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🗄️</div>
            <div class="feature-title">Structured SQLite Warehouse</div>
            <div class="feature-desc">Dual-layer relational storage separates raw scraped snapshots from cleaned, standardized production tables.</div>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📈</div>
            <div class="feature-title">Interactive Market Analytics</div>
            <div class="feature-desc">Filter by brand and CFA valuation range to uncover pricing distributions, median benchmarks, and market share.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    left_sec, right_sec = st.columns([1.3, 1])
    with left_sec:
        with st.container(border=True):
            st.markdown("#### ⚙️ How Our Data Pipeline Works")
            st.markdown("""
- **Step 1 — Data Collection:** Automated crawlers index listings from **Dakar-Auto** and **Gaaraas**.
- **Step 2 — Raw Archiving:** Unaltered HTML extracts are committed to `dakar_auto_raw` and `gaaraas_raw`.
- **Step 3 — Data Standardization:** Outliers, malformed prices, and duplicate records are cleaned into production tables.
- **Step 4 — Open Access:** Researchers and buyers can inspect tables, visualize trends, or export CSVs directly.
            """)

    with right_sec:
        with st.container(border=True):
            st.markdown("#### 🍩 Inventory Distribution by Source")
            if total_clean > 0:
                fig, ax = plt.subplots(figsize=(5, 3.1), dpi=150)
                fig.patch.set_alpha(0.0)
                sizes = [dakar_clean, gaaraas_clean]
                labels = [f"Dakar-Auto\n({dakar_clean:,})", f"Gaaraas\n({gaaraas_clean:,})"]
                colors = ["#1d4ed8", "#0ea5e9"]

                wedges, texts, autotexts = ax.pie(
                    sizes,
                    labels=labels,
                    autopct="%1.1f%%",
                    startangle=140,
                    colors=colors,
                    pctdistance=0.75,
                    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
                    textprops=dict(color="#0f172a", fontsize=9, fontweight="bold")
                )
                for autotext in autotexts:
                    autotext.set_color("white")
                    autotext.set_fontsize(8.5)
                ax.axis("equal")
                st.pyplot(fig, width="stretch")
                plt.close(fig)
            else:
                st.info("No cleaned records available yet.")

# --------------------------------------------------
# PAGE 2: MARKET ANALYTICS
# --------------------------------------------------
elif st.session_state.active_page == "Market Analytics":
    st.markdown("""
    <div class="page-header-box">
        <h2>📊 Market and Pricing Analytics</h2>
        <p>Filter cleaned listings by marketplace, brand, and CFA price range to analyze market trends.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c1, c2, c3 = st.columns([1.15, 1.35, 1.7])
        with c1:
            source = st.selectbox("Data Source", ["Combined (All Sources)", "Dakar-Auto", "Gaaraas"])

        if source == "Dakar-Auto":
            df = load_data("dakar_auto_cleaned")
        elif source == "Gaaraas":
            df = load_data("gaaraas_cleaned")
        else:
            df1 = load_data("dakar_auto_cleaned").assign(source="Dakar-Auto")
            df2 = load_data("gaaraas_cleaned").assign(source="Gaaraas")
            df = pd.concat([df1, df2], ignore_index=True)

        df["price_num"] = pd.to_numeric(df["price"], errors="coerce") if "price" in df.columns else pd.Series(dtype="float")

        with c2:
            if "brand" in df.columns:
                brands = sorted(df["brand"].dropna().unique().tolist())
                selected_brands = st.multiselect("Brand Filter", brands, placeholder="All Brands")
                if selected_brands:
                    df = df[df["brand"].isin(selected_brands)]

        with c3:
            valid_prices = df["price_num"].dropna()
            if not valid_prices.empty and valid_prices.min() < valid_prices.max():
                min_p, max_p = int(valid_prices.min()), int(valid_prices.max())
                price_range = st.slider("💰 Valuation Range (CFA)", min_p, max_p, (min_p, max_p))
                df = df[(df["price_num"].isna()) | ((df["price_num"] >= price_range[0]) & (df["price_num"] <= price_range[1]))]
                st.markdown(f"""
                <div class="price-range-pill">
                    <span class="tag">Budget Window</span>
                    <span><strong>{price_range[0]:,}</strong> &rarr; <strong>{price_range[1]:,} CFA</strong></span>
                </div>
                """, unsafe_allow_html=True)

    valid_prices = df["price_num"].dropna()
    avg_price = f"{valid_prices.mean():,.0f} CFA" if not valid_prices.empty else "N/A"
    median_price = f"{valid_prices.median():,.0f} CFA" if not valid_prices.empty else "N/A"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Matching Vehicles", f"{len(df):,}")
    m2.metric("Average Price", avg_price)
    m3.metric("Median Price", median_price)
    m4.metric("Data Attributes", f"{max(0, len(df.columns) - 2)}")

    st.markdown("<br>", unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)
    with ch1:
        with st.container(border=True):
            st.markdown("#### Vehicle Price Distribution (CFA)")
            if not valid_prices.empty:
                fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
                fig.patch.set_alpha(0.0)
                ax.set_facecolor("none")

                ax.hist(valid_prices, bins=30, color="#1d4ed8", edgecolor="#ffffff", linewidth=0.8, alpha=0.9)
                ax.axvline(valid_prices.median(), color="#0284c7", linestyle="--", linewidth=1.6, label=f"Median: {valid_prices.median():,.0f} CFA")

                ax.set_xlabel("Price (CFA)", fontsize=9, fontweight="bold", color="#334155")
                ax.set_ylabel("Vehicles", fontsize=9, fontweight="bold", color="#334155")
                ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f"{x/1e6:.1f}M" if x >= 1e6 else f"{x:,.0f}"))
                ax.grid(axis="y", linestyle=":", alpha=0.5, color="#94a3b8")
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.legend(frameon=False, fontsize=8.5)

                st.pyplot(fig, width="stretch")
                plt.close(fig)
            else:
                st.info("No numeric price data available.")

    with ch2:
        with st.container(border=True):
            st.markdown("#### Top 10 Brands by Average Price")
            if "brand" in df.columns and not valid_prices.empty:
                brand_price = (
                    df.dropna(subset=["brand", "price_num"])
                    .groupby("brand")["price_num"]
                    .mean()
                    .sort_values(ascending=True)
                    .tail(10)
                )
                fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
                fig.patch.set_alpha(0.0)
                ax.set_facecolor("none")

                bars = ax.barh(brand_price.index, brand_price.values, color="#0284c7", height=0.65)
                ax.set_xlabel("Average Price (CFA)", fontsize=9, fontweight="bold", color="#334155")
                ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: f"{x/1e6:.1f}M" if x >= 1e6 else f"{x:,.0f}"))
                ax.grid(axis="x", linestyle=":", alpha=0.5, color="#94a3b8")
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)

                for bar in bars:
                    w = bar.get_width()
                    ax.text(w, bar.get_y() + bar.get_height()/2, f" {w/1e6:.2f}M", va="center", fontsize=8, color="#0f172a", fontweight="bold")

                st.pyplot(fig, width="stretch")
                plt.close(fig)
            else:
                st.info("Brand or price columns unavailable.")

    with st.container(border=True):
        st.markdown("#### Cleaned Vehicle Listings Explorer")
        display_df = df.drop(columns=["price_num"], errors="ignore")
        st.dataframe(display_df, width="stretch", height=380)

# --------------------------------------------------
# PAGE 3: DATA DOWNLOADS
# --------------------------------------------------
elif st.session_state.active_page == "Data Downloads":
    st.markdown("""
    <div class="page-header-box">
        <h2>📥 Raw Data Downloads</h2>
        <p>Preview and export uncleaned CSV snapshots collected directly from Dakar-Auto and Gaaraas.</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🚘 Dakar-Auto Raw Dataset", "🚙 Gaaraas Raw Dataset"])

    for tab, (source, table_name) in zip(
        [tab1, tab2],
        [("Dakar-Auto", "dakar_auto_raw"), ("Gaaraas", "gaaraas_raw")]
    ):
        with tab:
            raw_df = load_data(table_name)
            c1, c2, c3 = st.columns([1, 1, 2])
            c1.metric("Total Rows", f"{raw_df.shape[0]:,}")
            c2.metric("Total Columns", f"{raw_df.shape[1]}")
            with c3:
                st.markdown("<div style='padding-top: 14px;'></div>", unsafe_allow_html=True)
                st.download_button(
                    label=f"⬇️ Download {source} Raw CSV",
                    data=raw_df.drop(columns=["id"], errors="ignore").to_csv(index=False).encode("utf-8"),
                    file_name=f"{source.lower().replace('-', '_')}_raw.csv",
                    mime="text/csv",
                    type="primary",
                    width="stretch"
                )

            st.markdown("##### Sample Preview (First 15 Rows)")
            st.dataframe(raw_df.head(15), width="stretch")

# --------------------------------------------------
# PAGE 4: SQL WAREHOUSE
# --------------------------------------------------
elif st.session_state.active_page == "SQL Warehouse":
    st.markdown("""
    <div class="page-header-box">
        <h2>🗄️ SQL Database Warehouse</h2>
        <p>Inspect relational table volumes and schema records inside <code>senegal_vehicles.db</code>.</p>
    </div>
    """, unsafe_allow_html=True)

    tables = {
        "Dakar-Auto Cleaned": "dakar_auto_cleaned",
        "Gaaraas Cleaned": "gaaraas_cleaned",
        "Dakar-Auto Raw": "dakar_auto_raw",
        "Gaaraas Raw": "gaaraas_raw"
    }

    cols = st.columns(4)
    total_records = 0
    for idx, (display_name, table_name) in enumerate(tables.items()):
        count = get_record_count(table_name)
        total_records += count
        cols[idx].metric(display_name, f"{count:,}")

    st.info(f"**Total Database Volume:** `{total_records:,}` records across 4 tables in `{DB_NAME}`")

    with st.container(border=True):
        selected_table_label = st.selectbox("Choose Table to Inspect:", list(tables.keys()))
        selected_table = tables[selected_table_label]
        sample_df = load_data(selected_table)
        st.markdown(f"##### Table Preview: `{selected_table}` (Top 20 Rows)")
        st.dataframe(sample_df.head(20), width="stretch")

# --------------------------------------------------
# PAGE 5: EVALUATION
# --------------------------------------------------
elif st.session_state.active_page == "Evaluation":
    st.markdown("""
    <div class="page-header-box">
        <h2>📝 Application Evaluation and Feedback</h2>
        <p>Help improve the Senegal Auto Market Intelligence platform by sharing your evaluation.</p>
    </div>
    """, unsafe_allow_html=True)

    google_form_url = (
        "https://docs.google.com/forms/d/e/"
        "1FAIpQLSd7UZBORggLBcZIfXNNL3pKKr8uEnjAyRyn7XJCLjPn3eYxig/viewform"
    )
    kobo_form_url = "https://ee.kobotoolbox.org/x/IAqH8TMl"

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("#### 📋 Google Forms Evaluation")
            st.write(
                "Submit feedback on platform usability, visual design, "
                "and analytical clarity using the Google Forms questionnaire."
            )
            st.link_button(
                "Open Google Forms Evaluation",
                google_form_url,
                type="primary",
                width="stretch"
            )

            with st.expander("Fill in Google Form inside this page"):
                google_embed_url = (
                    "https://docs.google.com/forms/d/e/"
                    "1FAIpQLSd7UZBORggLBcZIfXNNL3pKKr8uEnjAyRyn7XJCLjPn3eYxig/viewform"
                    "?embedded=true"
                )
                st.components.v1.iframe(
                    google_embed_url,
                    height=700,
                    scrolling=True
                )

    with col2:
        with st.container(border=True):
            st.markdown("#### 📱 KoboToolbox Evaluation")
            st.write(
                "Submit your evaluation using the KoboToolbox questionnaire. "
                "The form is also accessible on mobile devices."
            )
            st.link_button(
                "Open KoboToolbox Evaluation",
                kobo_form_url,
                type="primary",
                width="stretch"
            )

            with st.expander("Try to fill in Kobo form inside this page"):
                st.components.v1.iframe(
                    kobo_form_url,
                    height=700,
                    scrolling=True
                )

    st.markdown("""
    <div class="thank-you-banner">
        <div class="thank-you-icon">✨</div>
        <div>
            <div class="thank-you-title">Your Feedback Drives Better Market Intelligence</div>
            <p class="thank-you-text">
                Thank you for taking the time to evaluate the <strong>Senegal Auto Market</strong> platform. Your insights directly help us refine data accuracy and user experience.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------
# WEBSITE FOOTER
# --------------------------------------------------
st.markdown("""
<div class="web-footer">
    <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 1rem;">
        <div>
            <strong>🚘 SenegalAuto Intel</strong> — Automotive Data and Market Analytics Portal<br>
            <span>Powered by Selenium Web Scraping, SQLite Relational Storage and Streamlit.</span>
        </div>
        <div style="text-align: right;">
            <strong>Data Sources</strong><br>
            <span>Dakar-Auto • Gaaraas • Senegal Market Dataset</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
