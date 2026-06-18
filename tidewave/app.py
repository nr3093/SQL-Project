from shiny import App, ui, render
import pandas as pd

# ── MOCK DATA (replace with queries.py calls once DB is connected) ──
def mock_lineup(day=None):
    data = pd.DataFrame([
        {"Day": "Friday Aug 21",   "Time": "9:00 PM", "Artist": "Headliner Act",     "Genre": "Pop",       "Stage": "Boardwalk Main",  "Headliner": "Yes"},
        {"Day": "Friday Aug 21",   "Time": "7:00 PM", "Artist": "Featured Act 1",    "Genre": "R&B",       "Stage": "Casino Stage",    "Headliner": "No"},
        {"Day": "Friday Aug 21",   "Time": "5:00 PM", "Artist": "Opening Act 1",     "Genre": "Indie",     "Stage": "Beach Stage",     "Headliner": "No"},
        {"Day": "Saturday Aug 22", "Time": "9:00 PM", "Artist": "Saturday Headliner","Genre": "Hip-Hop",   "Stage": "Boardwalk Main",  "Headliner": "Yes"},
        {"Day": "Saturday Aug 22", "Time": "7:00 PM", "Artist": "Featured Act 2",    "Genre": "Electronic","Stage": "Casino Stage",    "Headliner": "No"},
        {"Day": "Saturday Aug 22", "Time": "5:00 PM", "Artist": "Opening Act 2",     "Genre": "Rock",      "Stage": "Beach Stage",     "Headliner": "No"},
        {"Day": "Sunday Aug 23",   "Time": "9:00 PM", "Artist": "Sunday Headliner",  "Genre": "Country",   "Stage": "Boardwalk Main",  "Headliner": "Yes"},
        {"Day": "Sunday Aug 23",   "Time": "7:00 PM", "Artist": "Featured Act 3",    "Genre": "Jazz",      "Stage": "Acoustic Corner", "Headliner": "No"},
        {"Day": "Sunday Aug 23",   "Time": "5:00 PM", "Artist": "Opening Act 3",     "Genre": "Latin",     "Stage": "Beach Stage",     "Headliner": "No"},
    ])
    if day and day != "All":
        data = data[data["Day"] == day]
    return data

def mock_tickets():
    return pd.DataFrame([
        {"Ticket Type": "General Admission (3-day)", "Price": "$229", "Capacity": 90000, "Remaining": 62400},
        {"Ticket Type": "VIP Pass (3-day)",          "Price": "$449", "Capacity": 27000, "Remaining": 18900},
        {"Ticket Type": "Platinum Pass (3-day)",     "Price": "$799", "Capacity":  9000, "Remaining":  6300},
        {"Ticket Type": "Family Pack (3-day)",       "Price": "$349", "Capacity":  9000, "Remaining":  7200},
        {"Ticket Type": "Day Pass (single day)",     "Price": "$89",  "Capacity": 45000, "Remaining": 38000},
    ])

def mock_activities(category=None):
    data = pd.DataFrame([
        {"Activity": "Surfboard Lessons",    "Category": "Beach",     "Location": "South Beach Zone",    "Capacity": 30},
        {"Activity": "Beach Volleyball",     "Category": "Beach",     "Location": "Central Beach Zone",  "Capacity": 24},
        {"Activity": "Paddleboard Tour",     "Category": "Beach",     "Location": "Marina Inlet",        "Capacity": 16},
        {"Activity": "Boardwalk Art Walk",   "Category": "Boardwalk", "Location": "Boardwalk Mile 1-2",  "Capacity": 200},
        {"Activity": "Saltwater Taffy Tour", "Category": "Boardwalk", "Location": "Steel Pier Area",     "Capacity": 50},
        {"Activity": "Casino Night (18+)",   "Category": "Casino",    "Location": "Caesars AC",          "Capacity": 500},
        {"Activity": "After-Party DJ Set",   "Category": "Casino",    "Location": "Hard Rock AC",        "Capacity": 300},
        {"Activity": "Beach Yoga at Sunrise","Category": "Wellness",  "Location": "North Beach Zone",    "Capacity": 40},
        {"Activity": "Food & Wine Tasting",  "Category": "Food",      "Location": "Boardwalk Pavilion",  "Capacity": 60},
    ])
    if category and category != "All":
        data = data[data["Category"] == category]
    return data

def mock_hotels():
    return pd.DataFrame([
        {"Hotel": "Caesars Atlantic City",  "District": "Boardwalk", "Stars": 5, "Distance": "500 ft",  "Room Type": "King",   "Festival Rate": "$289/night", "Available": 120},
        {"Hotel": "Hard Rock Hotel AC",     "District": "Boardwalk", "Stars": 4, "Distance": "800 ft",  "Room Type": "Queen",  "Festival Rate": "$229/night", "Available": 85},
        {"Hotel": "Resorts Casino Hotel",   "District": "Boardwalk", "Stars": 4, "Distance": "1,200 ft","Room Type": "Double", "Festival Rate": "$199/night", "Available": 60},
        {"Hotel": "Borgata Hotel Casino",   "District": "Marina",    "Stars": 5, "Distance": "1.1 mi",  "Room Type": "King",   "Festival Rate": "$319/night", "Available": 44},
        {"Hotel": "Golden Nugget AC",       "District": "Marina",    "Stars": 4, "Distance": "1.2 mi",  "Room Type": "Queen",  "Festival Rate": "$249/night", "Available": 32},
        {"Hotel": "Tropicana Atlantic City","District": "Boardwalk", "Stars": 3, "Distance": "900 ft",  "Room Type": "Double", "Festival Rate": "$179/night", "Available": 75},
    ])

def mock_group_schedule(group_type):
    schedules = {
        "family": [
            {"Day": "Friday",   "Time":  "2PM", "Plan": "Check in hotel + beach afternoon",          "Notes": "Kids love the beach — arrive early"},
            {"Day": "Friday",   "Time":  "7PM", "Plan": "Early show at Beach Stage",                  "Notes": "Family-friendly lineup"},
            {"Day": "Saturday", "Time": "10AM", "Plan": "Boardwalk walk + saltwater taffy",           "Notes": "Steel Pier has rides for kids"},
            {"Day": "Saturday", "Time":  "5PM", "Plan": "Activities Zone — beach volleyball + yoga",  "Notes": "Book in advance"},
            {"Day": "Saturday", "Time":  "8PM", "Plan": "Main Stage headliner",                       "Notes": "Arrive 45 min early for good spots"},
            {"Day": "Sunday",   "Time": "11AM", "Plan": "Brunch on the Boardwalk",                    "Notes": "White House Sub Shop is iconic"},
            {"Day": "Sunday",   "Time":  "4PM", "Plan": "Closing ceremony + Sunday headliner",        "Notes": "Earliest checkout Mon morning"},
        ],
        "friends": [
            {"Day": "Friday",   "Time":  "3PM", "Plan": "Arrive + hotel check-in",                   "Notes": "Split costs with group room block"},
            {"Day": "Friday",   "Time":  "8PM", "Plan": "Casino Stage + after-party at Hard Rock",   "Notes": "18+ only for casino venues"},
            {"Day": "Saturday", "Time": "12PM", "Plan": "Surfboard lessons at South Beach",           "Notes": "Book group slot for discount"},
            {"Day": "Saturday", "Time":  "6PM", "Plan": "VIP viewing area — Saturday headliner",      "Notes": "Upgrade worthwhile for this one"},
            {"Day": "Saturday", "Time": "11PM", "Plan": "Borgata after-party",                        "Notes": "Pre-buy tickets — sells out"},
            {"Day": "Sunday",   "Time":  "2PM", "Plan": "Boardwalk lunch + last acts",               "Notes": "Tony's Baltimore Grill for crab cakes"},
        ],
        "couples": [
            {"Day": "Friday",   "Time":  "4PM", "Plan": "Romantic beachfront check-in",              "Notes": "Request ocean view room at Caesars"},
            {"Day": "Friday",   "Time":  "7PM", "Plan": "Acoustic Corner — intimate evening show",   "Notes": "Best for couples — smaller crowd"},
            {"Day": "Saturday", "Time": "10AM", "Plan": "Sunrise beach yoga together",               "Notes": "Book 48 hrs in advance"},
            {"Day": "Saturday", "Time":  "7PM", "Plan": "VIP dinner + Saturday headliner",           "Notes": "Platinum includes backstage lounge"},
            {"Day": "Sunday",   "Time": "12PM", "Plan": "Food & wine tasting on the Boardwalk",     "Notes": "Reservation required"},
            {"Day": "Sunday",   "Time":  "6PM", "Plan": "Sunset at the beach + closing show",        "Notes": "Most romantic spot: Beach Stage end"},
        ],
        "solo": [
            {"Day": "Friday",   "Time":  "5PM", "Plan": "Social Match meetup — find your group",     "Notes": "Use the Social Match tab to connect"},
            {"Day": "Friday",   "Time":  "8PM", "Plan": "Explore all 4 stages — no fixed plan",      "Notes": "Solo = most flexible experience"},
            {"Day": "Saturday", "Time": "11AM", "Plan": "Paddleboard tour with strangers",            "Notes": "Great way to meet people"},
            {"Day": "Saturday", "Time":  "9PM", "Plan": "Headliner — GA floor for full experience",  "Notes": "Solo in the crowd is electric"},
            {"Day": "Sunday",   "Time":  "3PM", "Plan": "Boardwalk wander + food crawl",             "Notes": "Talk to vendors — locals know best"},
        ],
    }
    return pd.DataFrame(schedules.get(group_type, schedules["friends"]))

# ── CSS ─────────────────────────────────────────────────────
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

body {
    font-family: 'Inter', Arial, sans-serif !important;
    background-color: #040C1C !important;
    background-image:
        linear-gradient(to bottom, rgba(4,12,28,0.65) 0%, rgba(4,12,28,0.50) 40%, rgba(4,12,28,0.70) 100%),
        url('https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1920&q=80');
    background-size: cover;
    background-position: center top;
    background-attachment: fixed;
    background-repeat: no-repeat;
    min-height: 100vh;
    color: #FFFFFF !important;
}

/* Header */
.app-header {
    padding: 32px 40px 16px 40px;
    text-align: center;
}
.app-header h1 {
    font-size: 3rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -1px;
    text-shadow: 0 2px 20px rgba(0,0,0,0.6);
    margin: 0;
}
.app-header p {
    color: rgba(255,255,255,0.6);
    font-size: 1rem;
    margin: 6px 0 0 0;
}
.badge-live {
    display: inline-block;
    background: #0F6E56;
    color: white;
    font-size: 0.65rem;
    font-weight: 600;
    padding: 2px 10px;
    border-radius: 20px;
    letter-spacing: 1px;
    vertical-align: middle;
    margin-left: 10px;
}

/* Nav tabs */
.nav-tabs {
    border: none !important;
    background: rgba(255,255,255,0.07) !important;
    backdrop-filter: blur(12px) !important;
    border-radius: 12px !important;
    padding: 6px !important;
    margin: 0 24px 24px 24px !important;
    gap: 4px !important;
    display: flex !important;
}
.nav-tabs .nav-link {
    color: rgba(255,255,255,0.6) !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 18px !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    transition: all 0.2s !important;
}
.nav-tabs .nav-link:hover {
    color: #fff !important;
    background: rgba(255,255,255,0.1) !important;
}
.nav-tabs .nav-link.active {
    background: rgba(255,255,255,0.18) !important;
    color: #fff !important;
    font-weight: 600 !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important;
}

/* Tab content panels */
.tab-content {
    padding: 0 24px 40px 24px !important;
}

/* Glass card */
.glass-card {
    background: rgba(255,255,255,0.08) !important;
    backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 16px !important;
    padding: 28px !important;
    margin-bottom: 20px !important;
}

/* Sidebar */
.bslib-sidebar-layout > .sidebar {
    background: rgba(255,255,255,0.07) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    color: #fff !important;
}
.bslib-sidebar-layout > .sidebar .sidebar-title,
.bslib-sidebar-layout > .sidebar h4 {
    color: #fff !important;
    font-weight: 600 !important;
}
.bslib-sidebar-layout > .main {
    background: rgba(255,255,255,0.06) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    padding: 24px !important;
}

/* Form controls inside sidebar */
label { color: rgba(255,255,255,0.8) !important; font-size: 0.85rem !important; }
select.form-control, select.form-select, input.form-control {
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: #fff !important;
    border-radius: 8px !important;
}
.radio label { color: rgba(255,255,255,0.85) !important; }

/* Headings inside panels */
h3 {
    color: #fff !important;
    font-weight: 700 !important;
    margin-bottom: 16px !important;
    font-size: 1.4rem !important;
}
p { color: rgba(255,255,255,0.65) !important; }

/* Data table */
.dataframe, table {
    background: transparent !important;
    color: #fff !important;
    border-collapse: separate !important;
    border-spacing: 0 !important;
    width: 100% !important;
}
thead th {
    background: rgba(255,255,255,0.12) !important;
    color: rgba(255,255,255,0.7) !important;
    font-size: 0.75rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    padding: 10px 14px !important;
    border-bottom: 1px solid rgba(255,255,255,0.1) !important;
}
tbody tr {
    transition: background 0.15s !important;
}
tbody tr:hover {
    background: rgba(255,255,255,0.07) !important;
}
tbody td {
    padding: 10px 14px !important;
    border-bottom: 1px solid rgba(255,255,255,0.06) !important;
    font-size: 0.9rem !important;
    color: rgba(255,255,255,0.85) !important;
}

/* Button */
.btn-primary {
    background: linear-gradient(135deg, #0F6E56, #185FA5) !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 22px !important;
    font-weight: 600 !important;
    color: #fff !important;
    width: 100% !important;
}
.btn-primary:hover {
    opacity: 0.85 !important;
    transform: translateY(-1px) !important;
}

/* Numeric input */
input[type=number] {
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: #fff !important;
    border-radius: 8px !important;
}

hr { border-color: rgba(255,255,255,0.1) !important; margin: 0 24px 16px 24px !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); border-radius: 3px; }
"""

# ── UI ─────────────────────────────────────────────────────
app_ui = ui.page_fluid(

    ui.tags.style(CUSTOM_CSS),

    # Header
    ui.div(
        ui.h1([
            "🌊 TideWave Festival",
            ui.span("LIVE", class_="badge-live"),
        ]),
        ui.p("Atlantic City, NJ  ·  August 21 – 23, 2026"),
        class_="app-header"
    ),

    ui.hr(),

    # Tabs
    ui.navset_tab(

        # TAB 1: LINEUP
        ui.nav_panel("🎵 Lineup",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Filter"),
                    ui.input_select(
                        "lineup_day", "Day",
                        choices=["All", "Friday Aug 21", "Saturday Aug 22", "Sunday Aug 23"]
                    ),
                ),
                ui.h3("Artist Lineup"),
                ui.output_data_frame("tbl_lineup"),
            )
        ),

        # TAB 2: TICKETS
        ui.nav_panel("🎟 Tickets",
            ui.div(
                ui.h3("Ticket Availability"),
                ui.p("Live capacity counts — updated in real time from the database."),
                ui.output_data_frame("tbl_tickets"),
                class_="glass-card"
            )
        ),

        # TAB 3: ACTIVITIES
        ui.nav_panel("🏖 Activities",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Filter"),
                    ui.input_select(
                        "activity_cat", "Category",
                        choices=["All", "Beach", "Boardwalk", "Casino", "Wellness", "Food"]
                    ),
                ),
                ui.h3("Things To Do in Atlantic City"),
                ui.output_data_frame("tbl_activities"),
            )
        ),

        # TAB 4: HOTELS
        ui.nav_panel("🏨 Hotels",
            ui.div(
                ui.h3("Casino Hotel Partners"),
                ui.p("Festival room blocks — rates guaranteed through July 31, 2026."),
                ui.output_data_frame("tbl_hotels"),
                class_="glass-card"
            )
        ),

        # TAB 5: GROUP PLANNER
        ui.nav_panel("👥 Group Planner",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.h4("Traveling as..."),
                    ui.input_radio_buttons(
                        "group_type", "",
                        choices={"family": "👨‍👩‍👧 Family", "friends": "🎉 Friends",
                                 "couples": "💑 Couples", "solo": "🎧 Solo"},
                        selected="friends"
                    ),
                ),
                ui.h3("Your 3-Day Itinerary"),
                ui.output_data_frame("tbl_group_schedule"),
            )
        ),

        # TAB 6: SOCIAL MATCH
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
                ui.p("People with similar music taste attending TideWave Festival."),
                ui.output_data_frame("tbl_matches"),
            )
        ),

    ),
)

# ── SERVER ─────────────────────────────────────────────────
def server(input, output, session):

    @render.data_frame
    def tbl_lineup():
        return render.DataGrid(mock_lineup(input.lineup_day()), width="100%")

    @render.data_frame
    def tbl_tickets():
        return render.DataGrid(mock_tickets(), width="100%")

    @render.data_frame
    def tbl_activities():
        return render.DataGrid(mock_activities(input.activity_cat()), width="100%")

    @render.data_frame
    def tbl_hotels():
        return render.DataGrid(mock_hotels(), width="100%")

    @render.data_frame
    def tbl_group_schedule():
        return render.DataGrid(mock_group_schedule(input.group_type()), width="100%")

    @render.data_frame
    def tbl_matches():
        input.btn_match()  # re-run when button is clicked
        return render.DataGrid(pd.DataFrame([
            {"Name": "Alex M.",   "Group Type": "friends", "Shared Genres": 3},
            {"Name": "Jordan K.", "Group Type": "solo",    "Shared Genres": 2},
            {"Name": "Sam L.",    "Group Type": "couples", "Shared Genres": 2},
        ]), width="100%")

app = App(app_ui, server)
