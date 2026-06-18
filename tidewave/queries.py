from db import run_query
import pandas as pd

# ── LINEUP ─────────────────────────────────────────────────
def get_lineup(day: str = None) -> pd.DataFrame:
    """
    Return all performances, optionally filtered by day.
    day: 'Friday', 'Saturday', or 'Sunday'
    """
    sql = """
        SELECT
            p.performance_date,
            p.start_time,
            p.end_time,
            a.name        AS artist,
            a.genre,
            s.name        AS stage,
            p.is_headliner
        FROM Performance p
        JOIN Artist      a ON p.artist_id      = a.artist_id
        JOIN Stage       s ON p.stage_id       = s.stage_id
        ORDER BY p.performance_date, p.start_time
    """
    df = run_query(sql)
    if day:
        df = df[df["performance_date"].astype(str).str.contains(day)]
    return df

# ── TICKETS ────────────────────────────────────────────────
def get_ticket_availability() -> pd.DataFrame:
    """Show how many tickets remain per ticket type."""
    sql = """
        SELECT
            tt.name           AS ticket_type,
            tt.price,
            tt.capacity,
            tt.capacity - COUNT(t.ticket_id) AS remaining
        FROM Ticket_Type tt
        LEFT JOIN Ticket t ON tt.ticket_type_id = t.ticket_type_id
        GROUP BY tt.ticket_type_id, tt.name, tt.price, tt.capacity
        ORDER BY tt.price
    """
    return run_query(sql)

# ── ACTIVITIES ─────────────────────────────────────────────
def get_activities(category: str = None) -> pd.DataFrame:
    """Return all activities, optionally filtered by category."""
    sql = """
        SELECT
            name,
            category,
            location,
            description,
            max_capacity
        FROM Activity
        ORDER BY category, name
    """
    df = run_query(sql)
    if category and category != "All":
        df = df[df["category"] == category]
    return df

# ── VENDORS ────────────────────────────────────────────────
def get_vendors(zone: str = None) -> pd.DataFrame:
    """Return Boardwalk vendors, optionally filtered by zone."""
    sql = """
        SELECT
            name,
            vendor_type,
            zone,
            description
        FROM Boardwalk_Vendor
        ORDER BY zone, vendor_type
    """
    df = run_query(sql)
    if zone and zone != "All":
        df = df[df["zone"] == zone]
    return df

# ── HOTELS ─────────────────────────────────────────────────
def get_hotels() -> pd.DataFrame:
    """Return casino hotel partners with availability."""
    sql = """
        SELECT
            ch.name              AS hotel,
            ch.district,
            ch.stars,
            ch.distance_to_festival_ft,
            hb.room_type,
            hb.festival_rate,
            hb.rooms_available
        FROM Casino_Hotel ch
        JOIN Hotel_Block  hb ON ch.hotel_id = hb.hotel_id
        WHERE hb.rooms_available > 0
        ORDER BY ch.stars DESC, hb.festival_rate
    """
    return run_query(sql)

# ── GROUP PLANNER ──────────────────────────────────────────
def get_group_schedule(group_type: str) -> pd.DataFrame:
    """Return recommended schedule for a given group type."""
    sql = """
        SELECT
            gs.day,
            gs.time_slot,
            gs.recommendation,
            gs.notes
        FROM Group_Schedule gs
        JOIN "Group" g ON gs.group_id = g.group_id
        WHERE g.group_type = %(group_type)s
        ORDER BY gs.day, gs.time_slot
    """
    return run_query(sql, params={"group_type": group_type})

# ── SOCIAL MATCH ───────────────────────────────────────────
def get_social_matches(attendee_id: int) -> pd.DataFrame:
    """Find compatible attendees via self-JOIN on genre preferences."""
    sql = """
        SELECT
            a2.name        AS match_name,
            a2.group_type,
            COUNT(*)       AS shared_genres
        FROM Attendee a1
        JOIN Attendee a2
          ON a1.favorite_genre = a2.favorite_genre
         AND a1.attendee_id   != a2.attendee_id
        WHERE a1.attendee_id = %(attendee_id)s
        GROUP BY a2.attendee_id, a2.name, a2.group_type
        ORDER BY shared_genres DESC
        LIMIT 10
    """
    return run_query(sql, params={"attendee_id": attendee_id})
