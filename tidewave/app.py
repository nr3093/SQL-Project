"""
app.py — TideWave Festival Shiny App (Python)
Columbia University DBMS Class Project

This app connects to the professor's PostgreSQL server via db.py / queries.py.
If the database is not yet available, every tab falls back gracefully to
built-in mock data so the UI always runs during development.

Tabs:
  1. Lineup         — Q01 get_lineup()
  2. Tickets        — Q02 get_ticket_availability()
  3. Activities     — Q03 get_activities()
  4. Hotels         — Q05 get_hotels()
  5. Group Planner  — Q06 get_group_schedule()
  6. Social Match   — Q07 get_social_matches()
"""

from shiny import App, ui, render
import pandas as pd

# ── DATABASE CONNECTION (with graceful fallback) ────────────────────────────
# Import all query functions. If the DB server is unreachable at startup,
# DB_CONNECTED is set to False and every tab uses mock data instead.
try:
    from queries import (
        get_lineup,
        get_ticket_availability,
        get_activities,
        get_hotels,
        get_group_schedule,
        get_social_matches,
        get_revenue_summary,
    )
    # Quick connection test — fails fast if server is down
    from db import get_connection as _test_conn
    _c = _test_conn(); _c.close()
    DB_CONNECTED = True
except Exception:
    DB_CONNECTED = False


def _db(db_fn, fallback_fn, *args, **kwargs):
    """
    Try the real DB function; return fallback on any failure.
    This means the app keeps running even before ETL is complete.
    """
    if not DB_CONNECTED:
        return fallback_fn(*args, **kwargs)
    try:
        return db_fn(*args, **kwargs)
    except Exception:
        return fallback_fn(*args, **kwargs)


# ── MOCK DATA (fallback while DB is not yet loaded) ─────────────────────────
_LINEUP_MOCK = [
    {"Day": "Friday Aug 21",   "Date": "Aug 21", "Time": "9:00 PM", "Artist": "Headliner Act",      "Genre": "Pop",        "Stage": "Boardwalk Main",  "Headliner": True},
    {"Day": "Friday Aug 21",   "Date": "Aug 21", "Time": "7:00 PM", "Artist": "Featured Act 1",     "Genre": "R&B",        "Stage": "Casino Stage",    "Headliner": False},
    {"Day": "Friday Aug 21",   "Date": "Aug 21", "Time": "5:00 PM", "Artist": "Opening Act 1",      "Genre": "Indie",      "Stage": "Beach Stage",     "Headliner": False},
    {"Day": "Saturday Aug 22", "Date": "Aug 22", "Time": "9:00 PM", "Artist": "Saturday Headliner", "Genre": "Hip-Hop",    "Stage": "Boardwalk Main",  "Headliner": True},
    {"Day": "Saturday Aug 22", "Date": "Aug 22", "Time": "7:00 PM", "Artist": "Featured Act 2",     "Genre": "Electronic", "Stage": "Casino Stage",    "Headliner": False},
    {"Day": "Saturday Aug 22", "Date": "Aug 22", "Time": "5:00 PM", "Artist": "Opening Act 2",      "Genre": "Rock",       "Stage": "Beach Stage",     "Headliner": False},
    {"Day": "Sunday Aug 23",   "Date": "Aug 23", "Time": "9:00 PM", "Artist": "Sunday Headliner",   "Genre": "Country",    "Stage": "Boardwalk Main",  "Headliner": True},
    {"Day": "Sunday Aug 23",   "Date": "Aug 23", "Time": "7:00 PM", "Artist": "Featured Act 3",     "Genre": "Jazz",       "Stage": "Acoustic Corner", "Headliner": False},
    {"Day": "Sunday Aug 23",   "Date": "Aug 23", "Time": "5:00 PM", "Artist": "Opening Act 3",      "Genre": "Latin",      "Stage": "Beach Stage",     "Headliner": False},
]

_TICKETS_MOCK = [
    {"type": "General Admission", "subtitle": "3-Day Pass · Full Access",  "price": "$229", "emoji": "🎟",  "capacity": 90000, "sold": 27600, "color": "#3B82F6"},
    {"type": "VIP Pass",          "subtitle": "3-Day Pass · VIP Lounge",   "price": "$449", "emoji": "⭐", "capacity": 27000, "sold":  8100, "color": "#8B5CF6"},
    {"type": "Platinum Pass",     "subtitle": "3-Day · Backstage Access",  "price": "$799", "emoji": "💎", "capacity":  9000, "sold":  2700, "color": "#F59E0B"},
    {"type": "Family Pack",       "subtitle": "3-Day · 2 Adults 2 Kids",   "price": "$349", "emoji": "👨‍👩‍👧", "capacity":  9000, "sold":  1800, "color": "#10B981"},
    {"type": "Day Pass",          "subtitle": "Single Day · All Stages",   "price": "$89",  "emoji": "🌅", "capacity": 45000, "sold":  7000, "color": "#EC4899"},
]

# Emoji and color maps for DB ticket data
_TICKET_EMOJI  = {"General Admission": "🎟", "VIP Pass": "⭐", "Platinum Pass": "💎",
                  "Family Pack": "👨‍👩‍👧", "Day Pass": "🌅"}
_TICKET_COLOR  = {"General Admission": "#3B82F6", "VIP Pass": "#8B5CF6", "Platinum Pass": "#F59E0B",
                  "Family Pack": "#10B981", "Day Pass": "#EC4899"}
_TICKET_SUBTITLE = {"General Admission": "3-Day Pass · Full Access", "VIP Pass": "3-Day Pass · VIP Lounge",
                    "Platinum Pass": "3-Day · Backstage Access", "Family Pack": "3-Day · 2 Adults 2 Kids",
                    "Day Pass": "Single Day · All Stages"}

# Color maps for HTML builders
_STAGE_COLOR = {
    "Boardwalk Main":  {"bg": "rgba(245,158,11,0.25)",  "border": "#F59E0B", "text": "#FCD34D"},
    "Casino Stage":    {"bg": "rgba(139,92,246,0.25)",  "border": "#8B5CF6", "text": "#C4B5FD"},
    "Beach Stage":     {"bg": "rgba(14,165,233,0.25)",  "border": "#0EA5E9", "text": "#7DD3FC"},
    "Acoustic Corner": {"bg": "rgba(16,185,129,0.25)",  "border": "#10B981", "text": "#6EE7B7"},
}
_GENRE_COLOR = {
    "Pop": "#EC4899", "R&B": "#F97316", "Indie": "#84CC16",
    "Hip-Hop": "#EAB308", "Electronic": "#06B6D4", "Rock": "#EF4444",
    "Country": "#A78BFA", "Jazz": "#F59E0B", "Latin": "#F43F5E",
}


# ── MOCK FALLBACK FUNCTIONS ──────────────────────────────────────────────────
def _mock_lineup(day_filter):
    rows = [p for p in _LINEUP_MOCK if day_filter == "All" or p["Day"] == day_filter]
    return rows   # list of dicts — same shape build_lineup_html() expects

def _mock_tickets():
    return _TICKETS_MOCK   # list of dicts — same shape build_tickets_html() expects

def _mock_activities(category=None):
    data = pd.DataFrame([
        {"Activity": "Surfboard Lessons",    "Category": "Beach",     "Location": "South Beach Zone",   "Capacity": 30},
        {"Activity": "Beach Volleyball",     "Category": "Beach",     "Location": "Central Beach Zone", "Capacity": 24},
        {"Activity": "Paddleboard Tour",     "Category": "Beach",     "Location": "Marina Inlet",       "Capacity": 16},
        {"Activity": "Boardwalk Art Walk",   "Category": "Boardwalk", "Location": "Boardwalk Mile 1-2", "Capacity": 200},
        {"Activity": "Saltwater Taffy Tour", "Category": "Boardwalk", "Location": "Steel Pier Area",    "Capacity": 50},
        {"Activity": "Casino Night (18+)",   "Category": "Casino",    "Location": "Caesars AC",         "Capacity": 500},
        {"Activity": "After-Party DJ Set",   "Category": "Casino",    "Location": "Hard Rock AC",       "Capacity": 300},
        {"Activity": "Beach Yoga at Sunrise","Category": "Wellness",  "Location": "North Beach Zone",   "Capacity": 40},
        {"Activity": "Food & Wine Tasting",  "Category": "Food",      "Location": "Boardwalk Pavilion", "Capacity": 60},
    ])
    if category and category != "All":
        data = data[data["Category"] == category]
    return data

def _mock_hotels():
    return pd.DataFrame([
        {"Hotel": "Caesars Atlantic City",   "District": "Boardwalk", "Stars": 5, "Distance (ft)": 500,  "Room Type": "King",   "Festival Rate": "$289/night", "Available": 120},
        {"Hotel": "Hard Rock Hotel AC",      "District": "Boardwalk", "Stars": 4, "Distance (ft)": 800,  "Room Type": "Queen",  "Festival Rate": "$229/night", "Available": 85},
        {"Hotel": "Resorts Casino Hotel",    "District": "Boardwalk", "Stars": 4, "Distance (ft)": 1200, "Room Type": "Double", "Festival Rate": "$199/night", "Available": 60},
        {"Hotel": "Borgata Hotel Casino",    "District": "Marina",    "Stars": 5, "Distance (ft)": 5808, "Room Type": "King",   "Festival Rate": "$319/night", "Available": 44},
        {"Hotel": "Golden Nugget AC",        "District": "Marina",    "Stars": 4, "Distance (ft)": 6336, "Room Type": "Queen",  "Festival Rate": "$249/night", "Available": 32},
        {"Hotel": "Tropicana Atlantic City", "District": "Boardwalk", "Stars": 3, "Distance (ft)": 900,  "Room Type": "Double", "Festival Rate": "$179/night", "Available": 75},
    ])

def _mock_group_schedule(group_type):
    schedules = {
        "family":  [{"Day": "Friday",   "Time": "2:00 PM",  "Plan": "Check in hotel + beach afternoon",    "Notes": "Kids love the beach — arrive early"},
                    {"Day": "Friday",   "Time": "7:00 PM",  "Plan": "Early show at Beach Stage",           "Notes": "Family-friendly lineup"},
                    {"Day": "Saturday", "Time": "10:00 AM", "Plan": "Boardwalk walk + saltwater taffy",    "Notes": "Steel Pier has rides for kids"},
                    {"Day": "Saturday", "Time": "5:00 PM",  "Plan": "Activities Zone — volleyball + yoga", "Notes": "Book in advance"},
                    {"Day": "Saturday", "Time": "8:00 PM",  "Plan": "Main Stage headliner",                "Notes": "Arrive 45 min early"},
                    {"Day": "Sunday",   "Time": "11:00 AM", "Plan": "Brunch on the Boardwalk",             "Notes": "White House Sub Shop is iconic"},
                    {"Day": "Sunday",   "Time": "4:00 PM",  "Plan": "Closing ceremony + Sunday headliner", "Notes": "Earliest checkout Mon morning"}],
        "friends": [{"Day": "Friday",   "Time": "3:00 PM",  "Plan": "Arrive + hotel check-in",             "Notes": "Split costs with group room block"},
                    {"Day": "Friday",   "Time": "8:00 PM",  "Plan": "Casino Stage + after-party Hard Rock", "Notes": "18+ only for casino venues"},
                    {"Day": "Saturday", "Time": "12:00 PM", "Plan": "Surfboard lessons at South Beach",     "Notes": "Book group slot for discount"},
                    {"Day": "Saturday", "Time": "6:00 PM",  "Plan": "VIP viewing — Saturday headliner",    "Notes": "Upgrade worthwhile for this one"},
                    {"Day": "Saturday", "Time": "11:00 PM", "Plan": "Borgata after-party",                 "Notes": "Pre-buy tickets — sells out"},
                    {"Day": "Sunday",   "Time": "2:00 PM",  "Plan": "Boardwalk lunch + last acts",         "Notes": "Tony's Baltimore Grill for crab cakes"}],
        "couples": [{"Day": "Friday",   "Time": "4:00 PM",  "Plan": "Romantic beachfront check-in",        "Notes": "Request ocean view room at Caesars"},
                    {"Day": "Friday",   "Time": "7:00 PM",  "Plan": "Acoustic Corner — intimate show",     "Notes": "Best for couples — smaller crowd"},
                    {"Day": "Saturday", "Time": "10:00 AM", "Plan": "Sunrise beach yoga together",         "Notes": "Book 48 hrs in advance"},
                    {"Day": "Saturday", "Time": "7:00 PM",  "Plan": "VIP dinner + Saturday headliner",    "Notes": "Platinum includes backstage lounge"},
                    {"Day": "Sunday",   "Time": "12:00 PM", "Plan": "Food & wine tasting on the Boardwalk","Notes": "Reservation required"},
                    {"Day": "Sunday",   "Time": "6:00 PM",  "Plan": "Sunset at the beach + closing show", "Notes": "Most romantic: Beach Stage end"}],
        "solo":    [{"Day": "Friday",   "Time": "5:00 PM",  "Plan": "Social Match meetup — find your group","Notes": "Use the Social Match tab"},
                    {"Day": "Friday",   "Time": "8:00 PM",  "Plan": "Explore all 4 stages freely",         "Notes": "Solo = most flexible experience"},
                    {"Day": "Saturday", "Time": "11:00 AM", "Plan": "Paddleboard tour with strangers",     "Notes": "Great way to meet people"},
                    {"Day": "Saturday", "Time": "9:00 PM",  "Plan": "Headliner — GA floor experience",    "Notes": "Solo in the crowd is electric"},
                    {"Day": "Sunday",   "Time": "3:00 PM",  "Plan": "Boardwalk wander + food crawl",      "Notes": "Talk to vendors — locals know best"}],
    }
    return pd.DataFrame(schedules.get(group_type, schedules["friends"]))

def _mock_matches():
    return pd.DataFrame([
        {"match_name": "Alex M.",   "group_type": "friends", "shared_genre": "Pop",     "match_score": 3},
        {"match_name": "Jordan K.", "group_type": "solo",    "shared_genre": "Hip-Hop", "match_score": 2},
        {"match_name": "Sam L.",    "group_type": "couples", "shared_genre": "Pop",     "match_score": 2},
    ])


# ── DB → HTML ADAPTERS ───────────────────────────────────────────────────────
def _lineup_to_cards(df_or_list, day_filter="All"):
    """
    Convert either a DB DataFrame or mock list to the card-list format
    expected by build_lineup_html().
    """
    if isinstance(df_or_list, pd.DataFrame):
        rows = []
        for _, r in df_or_list.iterrows():
            d = pd.Timestamp(r["performance_date"])
            day_label = d.strftime("%A %b %-d")   # 'Friday Aug 21'
            rows.append({
                "Day":       day_label,
                "Date":      d.strftime("%b %-d"),
                "Time":      str(r["start_time"]),
                "Artist":    r["artist"],
                "Genre":     r["genre"],
                "Stage":     r["stage"],
                "Headliner": bool(r["is_headliner"]),
            })
        if day_filter != "All":
            rows = [r for r in rows if day_filter in r["Day"]]
        return rows
    # already mock list
    return [p for p in df_or_list if day_filter == "All" or p["Day"] == day_filter]


def _tickets_to_cards(df_or_list):
    """
    Convert DB DataFrame or mock list to the dict list expected by
    build_tickets_html().
    """
    if isinstance(df_or_list, pd.DataFrame):
        cards = []
        for _, r in df_or_list.iterrows():
            name = r["ticket_type"]
            cards.append({
                "type":     name,
                "subtitle": _TICKET_SUBTITLE.get(name, ""),
                "price":    f"${int(r['price'])}",
                "emoji":    _TICKET_EMOJI.get(name, "🎟"),
                "capacity": int(r["capacity"]),
                "sold":     int(r["sold"]),
                "color":    _TICKET_COLOR.get(name, "#888"),
            })
        return cards
    return df_or_list   # already mock list


# ── HTML BUILDERS ────────────────────────────────────────────────────────────
def build_lineup_html(rows):
    """Build performance cards HTML from a list of row dicts."""
    total_artists    = len(_LINEUP_MOCK)
    total_headliners = sum(1 for p in _LINEUP_MOCK if p["Headliner"])
    total_stages     = len(set(p["Stage"] for p in _LINEUP_MOCK))

    stats = f"""
    <div style="display:flex; gap:12px; margin-bottom:24px; flex-wrap:wrap;">
      <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12);
                  border-radius:12px; padding:14px 22px; text-align:center; flex:1; min-width:100px;">
        <div style="font-size:1.6rem; font-weight:700; color:#fff;">{total_artists}</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.5); margin-top:2px;">Artists</div>
      </div>
      <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12);
                  border-radius:12px; padding:14px 22px; text-align:center; flex:1; min-width:100px;">
        <div style="font-size:1.6rem; font-weight:700; color:#F59E0B;">{total_headliners}</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.5); margin-top:2px;">Headliners</div>
      </div>
      <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12);
                  border-radius:12px; padding:14px 22px; text-align:center; flex:1; min-width:100px;">
        <div style="font-size:1.6rem; font-weight:700; color:#0EA5E9;">{total_stages}</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.5); margin-top:2px;">Stages</div>
      </div>
      <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12);
                  border-radius:12px; padding:14px 22px; text-align:center; flex:1; min-width:100px;">
        <div style="font-size:1.6rem; font-weight:700; color:#10B981;">3</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.5); margin-top:2px;">Days</div>
      </div>
    </div>"""

    cards = ""
    current_day = ""
    for p in rows:
        sc = _STAGE_COLOR.get(p["Stage"], {"bg": "rgba(255,255,255,0.1)", "border": "#888", "text": "#ccc"})
        gc = _GENRE_COLOR.get(p["Genre"], "#888")
        is_hl = p["Headliner"]
        if p["Day"] != current_day:
            current_day = p["Day"]
            cards += f'<div style="font-size:0.7rem; font-weight:700; letter-spacing:0.1em; color:rgba(255,255,255,0.4); text-transform:uppercase; margin:20px 0 8px 0; padding-left:4px;">{p["Day"]}</div>'
        glow    = "box-shadow: 0 0 0 1px rgba(245,158,11,0.4), 0 4px 20px rgba(245,158,11,0.15);" if is_hl else ""
        star    = "⭐ " if is_hl else ""
        hl_badge = '<span style="background:#F59E0B; color:#1A0A00; font-size:0.65rem; font-weight:800; padding:2px 8px; border-radius:20px; letter-spacing:0.06em; margin-left:8px;">HEADLINER</span>' if is_hl else ""
        cards += f"""
        <div style="background:{'rgba(245,158,11,0.08)' if is_hl else 'rgba(255,255,255,0.05)'};
                    border:1px solid {'rgba(245,158,11,0.3)' if is_hl else 'rgba(255,255,255,0.08)'};
                    border-radius:14px; padding:16px 20px; margin-bottom:10px;
                    display:flex; align-items:center; gap:20px; {glow}">
          <div style="min-width:72px; text-align:center;">
            <div style="font-size:1rem; font-weight:700; color:#fff;">{p['Time']}</div>
          </div>
          <div style="width:1px; height:40px; background:rgba(255,255,255,0.1);"></div>
          <div style="flex:1;">
            <div style="font-size:1.05rem; font-weight:700; color:#fff; margin-bottom:6px;">
              {star}{p['Artist']}{hl_badge}
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
              <span style="background:{gc}22; color:{gc}; border:1px solid {gc}44; font-size:0.72rem; font-weight:600; padding:2px 10px; border-radius:20px;">{p['Genre']}</span>
              <span style="background:{sc['bg']}; color:{sc['text']}; border:1px solid {sc['border']}44; font-size:0.72rem; font-weight:600; padding:2px 10px; border-radius:20px;">🎪 {p['Stage']}</span>
            </div>
          </div>
        </div>"""
    return f'<div style="font-family:Inter,Arial,sans-serif;">{stats}{cards}</div>'


def build_tickets_html(cards):
    """Build ticket availability cards from a list of dicts."""
    html_cards = ""
    for t in cards:
        pct_sold     = round(t["sold"] / t["capacity"] * 100)
        pct_left     = 100 - pct_sold
        remaining    = t["capacity"] - t["sold"]
        urgency_col  = "#EF4444" if pct_left < 20 else "#F59E0B" if pct_left < 40 else "#10B981"
        urgency_text = "Almost sold out!" if pct_left < 20 else "Selling fast" if pct_left < 40 else "Available"
        html_cards += f"""
        <div style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.10);
                    border-radius:16px; padding:22px 24px; margin-bottom:14px;">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:14px;">
            <div>
              <div style="font-size:1.1rem; font-weight:700; color:#fff;">{t['emoji']}  {t['type']}</div>
              <div style="font-size:0.78rem; color:rgba(255,255,255,0.45); margin-top:3px;">{t['subtitle']}</div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:1.5rem; font-weight:800; color:{t['color']};">{t['price']}</div>
              <div style="font-size:0.7rem; color:{urgency_col}; font-weight:600; margin-top:2px;">{urgency_text}</div>
            </div>
          </div>
          <div style="background:rgba(255,255,255,0.08); border-radius:999px; height:8px; margin-bottom:10px; overflow:hidden;">
            <div style="height:100%; width:{pct_sold}%; background:linear-gradient(90deg,{t['color']},{t['color']}99); border-radius:999px;"></div>
          </div>
          <div style="display:flex; justify-content:space-between; font-size:0.78rem; color:rgba(255,255,255,0.45);">
            <span>🎟 {remaining:,} remaining of {t['capacity']:,}</span>
            <span>{pct_sold}% sold</span>
          </div>
        </div>"""

    total_sold = sum(t["sold"] for t in cards)
    total_cap  = sum(t["capacity"] for t in cards)
    overall    = round(total_sold / total_cap * 100)
    summary = f"""
    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.08);
                border-radius:16px; padding:18px 24px; margin-bottom:20px; display:flex; gap:28px; flex-wrap:wrap;">
      <div><div style="font-size:0.7rem; color:rgba(255,255,255,0.4); text-transform:uppercase; letter-spacing:0.08em;">Total Sold</div>
           <div style="font-size:1.4rem; font-weight:800; color:#fff; margin-top:2px;">{total_sold:,}</div></div>
      <div><div style="font-size:0.7rem; color:rgba(255,255,255,0.4); text-transform:uppercase; letter-spacing:0.08em;">Total Capacity</div>
           <div style="font-size:1.4rem; font-weight:800; color:#fff; margin-top:2px;">{total_cap:,}</div></div>
      <div><div style="font-size:0.7rem; color:rgba(255,255,255,0.4); text-transform:uppercase; letter-spacing:0.08em;">Overall Fill Rate</div>
           <div style="font-size:1.4rem; font-weight:800; color:#10B981; margin-top:2px;">{overall}%</div></div>
    </div>"""
    return f'<div style="font-family:Inter,Arial,sans-serif;">{summary}{html_cards}</div>'


# ── CSS ──────────────────────────────────────────────────────────────────────
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

body {
    font-family: 'Inter', Arial, sans-serif !important;
    background-color: #040C1C !important;
    background-image:
        linear-gradient(to bottom, rgba(4,12,28,0.65) 0%, rgba(4,12,28,0.50) 40%, rgba(4,12,28,0.70) 100%),
        url('https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1920&q=80');
    background-size: cover;
    background-position: center top;
    background-attachment: fixed;
    min-height: 100vh;
    color: #FFFFFF !important;
}
.app-header { padding: 32px 40px 16px 40px; text-align: center; }
.app-header h1 { font-size: 3rem; font-weight: 800; color: #fff;
    letter-spacing: -1px; text-shadow: 0 2px 20px rgba(0,0,0,0.6); margin: 0; }
.app-header p { color: rgba(255,255,255,0.6); font-size: 1rem; margin: 6px 0 0 0; }
.badge-live { display:inline-block; background:#0F6E56; color:white; font-size:0.65rem;
    font-weight:700; padding:2px 10px; border-radius:20px; letter-spacing:1px;
    vertical-align:middle; margin-left:10px; }
.badge-mock { display:inline-block; background:#856404; color:#fff; font-size:0.65rem;
    font-weight:700; padding:2px 10px; border-radius:20px; letter-spacing:1px;
    vertical-align:middle; margin-left:6px; }
.db-banner { margin: 0 24px 12px 24px; padding: 8px 16px; border-radius: 8px;
    font-size: 0.8rem; font-weight: 600; text-align: center; }
.db-banner.connected  { background:rgba(15,110,86,0.25); border:1px solid #0F6E56; color:#6EE7B7; }
.db-banner.mock       { background:rgba(133,100,4,0.25); border:1px solid #856404; color:#FCD34D; }
.nav-tabs { border:none !important; background:rgba(255,255,255,0.07) !important;
    backdrop-filter:blur(12px) !important; border-radius:12px !important;
    padding:6px !important; margin:0 24px 24px 24px !important; display:flex !important; }
.nav-tabs .nav-link { color:rgba(255,255,255,0.6) !important; border:none !important;
    border-radius:8px !important; padding:10px 18px !important;
    font-size:0.9rem !important; font-weight:500 !important; }
.nav-tabs .nav-link:hover { color:#fff !important; background:rgba(255,255,255,0.1) !important; }
.nav-tabs .nav-link.active { background:rgba(255,255,255,0.18) !important; color:#fff !important;
    font-weight:700 !important; box-shadow:0 2px 8px rgba(0,0,0,0.2) !important; }
.tab-content { padding: 0 24px 40px 24px !important; }
.bslib-sidebar-layout > .sidebar {
    background:rgba(255,255,255,0.07) !important; backdrop-filter:blur(12px) !important;
    border:1px solid rgba(255,255,255,0.1) !important; border-radius:16px !important; color:#fff !important; }
.bslib-sidebar-layout > .sidebar h4, .bslib-sidebar-layout > .sidebar label {
    color:rgba(255,255,255,0.85) !important; }
.bslib-sidebar-layout > .main {
    background:rgba(255,255,255,0.06) !important; backdrop-filter:blur(12px) !important;
    border:1px solid rgba(255,255,255,0.1) !important; border-radius:16px !important; padding:24px !important; }
select.form-select, select.form-control, input.form-control, input[type=number] {
    background:rgba(255,255,255,0.12) !important; border:1px solid rgba(255,255,255,0.2) !important;
    color:#fff !important; border-radius:8px !important; }
.radio label { color:rgba(255,255,255,0.85) !important; }
.btn-primary { background:linear-gradient(135deg,#0F6E56,#185FA5) !important;
    border:none !important; border-radius:10px !important; padding:10px 22px !important;
    font-weight:700 !important; color:#fff !important; width:100% !important; }
h3 { color:#fff !important; font-weight:700 !important; margin-bottom:16px !important; }
p { color:rgba(255,255,255,0.65) !important; }
.dataframe, table { background:transparent !important; color:#fff !important;
    border-collapse:separate !important; border-spacing:0 !important; width:100% !important; }
thead th { background:rgba(255,255,255,0.12) !important; color:rgba(255,255,255,0.7) !important;
    font-size:0.75rem !important; text-transform:uppercase !important; letter-spacing:0.06em !important;
    padding:10px 14px !important; border-bottom:1px solid rgba(255,255,255,0.1) !important; }
tbody tr:hover { background:rgba(255,255,255,0.07) !important; }
tbody td { padding:10px 14px !important; border-bottom:1px solid rgba(255,255,255,0.06) !important;
    font-size:0.9rem !important; color:rgba(255,255,255,0.85) !important; }
.glass-card { background:rgba(255,255,255,0.08) !important; backdrop-filter:blur(16px) !important;
    border:1px solid rgba(255,255,255,0.12) !important; border-radius:16px !important;
    padding:28px !important; margin-bottom:20px !important; }
hr { border-color:rgba(255,255,255,0.1) !important; margin:0 24px 16px 24px !important; }
::-webkit-scrollbar { width:6px; }
::-webkit-scrollbar-thumb { background:rgba(255,255,255,0.2); border-radius:3px; }
"""

# ── UI ───────────────────────────────────────────────────────────────────────
_db_badge = "" if DB_CONNECTED else '<span class="badge-mock">MOCK DATA</span>'
_db_banner_cls  = "db-banner connected" if DB_CONNECTED else "db-banner mock"
_db_banner_text = (
    "✅ Connected to professor's PostgreSQL server — live data"
    if DB_CONNECTED else
    "⚠️ Database not connected — showing mock data. Fill in db.py credentials when the server is ready."
)

app_ui = ui.page_fluid(
    ui.tags.style(CUSTOM_CSS),

    ui.div(
        ui.h1(["🌊 TideWave Festival",
               ui.span("LIVE", class_="badge-live"),
               ui.HTML(_db_badge)]),
        ui.p("Atlantic City, NJ  ·  August 21 – 23, 2026"),
        class_="app-header"
    ),
    ui.hr(),
    ui.div(_db_banner_text, class_=_db_banner_cls),

    ui.navset_tab(

        # TAB 1 — LINEUP (Q01)
        ui.nav_panel("🎵 Lineup",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Filter by Day"),
                    ui.input_select("lineup_day", "", choices=[
                        "All", "Friday Aug 21", "Saturday Aug 22", "Sunday Aug 23"
                    ]),
                ),
                ui.output_ui("lineup_cards"),
            )
        ),

        # TAB 2 — TICKETS (Q02)
        ui.nav_panel("🎟 Tickets",
            ui.div(
                ui.h3("Ticket Availability"),
                ui.output_ui("ticket_cards"),
                class_="glass-card"
            )
        ),

        # TAB 3 — ACTIVITIES (Q03)
        ui.nav_panel("🏖 Activities",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Filter"),
                    ui.input_select("activity_cat", "Category", choices=[
                        "All", "Beach", "Boardwalk", "Casino", "Wellness", "Food"
                    ]),
                ),
                ui.h3("Things To Do in Atlantic City"),
                ui.output_data_frame("tbl_activities"),
            )
        ),

        # TAB 4 — HOTELS (Q05)
        ui.nav_panel("🏨 Hotels",
            ui.div(
                ui.h3("Casino Hotel Partners"),
                ui.p("Festival room blocks — rates guaranteed through July 31, 2026."),
                ui.output_data_frame("tbl_hotels"),
                class_="glass-card"
            )
        ),

        # TAB 5 — GROUP PLANNER (Q06)
        ui.nav_panel("👥 Group Planner",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Traveling as..."),
                    ui.input_radio_buttons("group_type", "", choices={
                        "family": "👨‍👩‍👧 Family", "friends": "🎉 Friends",
                        "couples": "💑 Couples", "solo": "🎧 Solo"
                    }, selected="friends"),
                ),
                ui.h3("Your 3-Day Itinerary"),
                ui.output_data_frame("tbl_group_schedule"),
            )
        ),

        # TAB 6 — SOCIAL MATCH (Q07)
        ui.nav_panel("💬 Social Match",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Find Your People"),
                    ui.p("Enter your attendee ID to find festival-goers with similar music taste.",
                         style="color:rgba(255,255,255,0.5); font-size:0.8rem;"),
                    ui.input_numeric("attendee_id", "Your Attendee ID", value=1, min=1),
                    ui.input_action_button("btn_match", "🔍 Find Matches", class_="btn-primary"),
                ),
                ui.h3("Your Best Matches"),
                ui.output_data_frame("tbl_matches"),
            )
        ),
    ),
)


# ── SERVER ───────────────────────────────────────────────────────────────────
def server(input, output, session):

    # Q01 — Lineup
    @render.ui
    def lineup_cards():
        day = input.lineup_day()
        raw = _db(
            lambda: get_lineup(),
            lambda: _LINEUP_MOCK
        )
        return ui.HTML(build_lineup_html(_lineup_to_cards(raw, day)))

    # Q02 — Tickets
    @render.ui
    def ticket_cards():
        raw = _db(get_ticket_availability, _mock_tickets)
        return ui.HTML(build_tickets_html(_tickets_to_cards(raw)))

    # Q03 — Activities
    @render.data_frame
    def tbl_activities():
        df = _db(
            lambda: get_activities(input.activity_cat()),
            lambda: _mock_activities(input.activity_cat())
        )
        return render.DataGrid(df, width="100%")

    # Q05 — Hotels
    @render.data_frame
    def tbl_hotels():
        df = _db(get_hotels, _mock_hotels)
        return render.DataGrid(df, width="100%")

    # Q06 — Group Planner
    @render.data_frame
    def tbl_group_schedule():
        df = _db(
            lambda: get_group_schedule(input.group_type()),
            lambda: _mock_group_schedule(input.group_type())
        )
        return render.DataGrid(df, width="100%")

    # Q07 — Social Match
    @render.data_frame
    def tbl_matches():
        input.btn_match()   # re-run when button clicked
        df = _db(
            lambda: get_social_matches(input.attendee_id()),
            _mock_matches
        )
        return render.DataGrid(df, width="100%")


app = App(app_ui, server)