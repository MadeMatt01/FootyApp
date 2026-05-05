import streamlit as st
import pandas as pd
import numpy as np
import os
from scipy.stats import poisson
import seaborn as sns
import matplotlib.pyplot as plt

# --- 1. SETTINGS & CONFIG ---
st.set_page_config(page_title="Footy App", layout="wide")

# --- 2. ELITE CSS STYLING ---
SLIDES = {
    "gular": "https://static01.nyt.com/athletic/uploads/wp/2024/08/12070633/GettyImages-2164704526-2048x1365.jpg",
    "yamal": "https://i.guim.co.uk/img/media/3f97dcf1fb70319cf5930c93642df4645dc29218/0_153_6000_3600/master/6000.jpg?width=620&dpr=2&s=none&crop=none",
    "downman": "https://www.reuters.com/resizer/v2/T4ICMMPZVZKEPOJ5PS3VKGNSCI.jpg?auth=03582d93be0f0d25e214be882f8e8a594a29aa1ad8ef637011097c311e2eb405&width=1080&quality=80",
    "olise": "https://platform.bavarianfootballworks.com/wp-content/uploads/sites/24/2025/09/gettyimages-2235238360.jpg?quality=90&strip=all&crop=0%2C5.5777081553214%2C100%2C88.844583689357&w=1080",
    "yildiz": "https://i.ytimg.com/vi/O4Ngej7mYik/oardefault.jpg?sqp=-oaymwEYCJUDENAFSFqQAgHyq4qpAwcIARUAAIhC&rs=AOn4CLAe_agXxF-McX6qdv-AjRDWz2njCA&usqp=CCk",
    "jamal": "https://img.fcbayern.com/image/upload/f_auto/q_auto/ar_2:1,c_fill,g_custom,w_1280,dpr_2/v1731174167/cms/public/images/fcbayern-com/homepage/Saison-24-25/Spieler/Musiala/241109-jamal-musiala-ima.jpg",
    "nico": "https://www.idman.biz/media/2026/03/05/1920x1280/niko.webp?v=1772697116"
}

FUT_BCG_URL = "https://www.kellwoodlighting.co.uk/media/uploads/cat-481/stadium-floodlight-design.webp?Width=1024&Height=573"

st.markdown(f"""
    <style>
    /* Main App Background */
    .stApp {{ 
        background-image: linear-gradient(rgba(14, 17, 23, 0.8), rgba(14, 17, 23, 0.6)), url("{FUT_BCG_URL}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #ffffff; 
    }}
    
    /* SLIDESHOW KEYFRAMES */
    @keyframes sidebar-fade {{
        0%, 14% {{ background-image: url("{SLIDES['gular']}"); }}
        15%, 29% {{ background-image: url("{SLIDES['yamal']}"); }}
        30%, 44% {{ background-image: url("{SLIDES['downman']}"); }}
        45%, 59% {{ background-image: url("{SLIDES['olise']}"); }}
        60%, 74% {{ background-image: url("{SLIDES['yildiz']}"); }}
        75%, 89% {{ background-image: url("{SLIDES['jamal']}"); }}
        90%, 100% {{ background-image: url("{SLIDES['nico']}"); }}
    }}

    /* SIDEBAR READABILITY UPGRADE */
    [data-testid="stSidebar"] {{
        animation: sidebar-fade 35s infinite;
        background-size: cover;
        background-position: center;
        border-right: 2px solid #00ffcc;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        background-color: rgba(0, 0, 0, 0.4) !important;
        backdrop-filter: blur(3px);
    }}

    /* Fix the "Home Team" / "Away Team" Labels */
    [data-testid="stWidgetLabel"] p {{
        color: #00ffcc !important; 
        font-weight: 900 !important;
        font-size: 1.1rem !important;
    }}

    /* Fix the Sidebar Title */
    [data-testid="stSidebar"] h1 {{
        color: #00ffcc !important;
        font-weight: 900 !important;
    }}

    /* Metric Labels */
    [data-testid="stMetricLabel"] {{
        color: #ffffff !important;
        font-weight: 900 !important;
        text-shadow: 2px 2px 4px #000000 !important;
    }}
    
    /* Metric Values */
    [data-testid="stMetricValue"] {{ 
        color: #00ffcc !important; 
        font-weight: 900 !important; 
    }}

    /* --- FOOTER --- */
    .footer-warning {{
        padding: 20px;
        background: rgba(0, 0, 0, 0.8);
        border: 1px solid #ff4b4b;
        border-radius: 12px;
        margin-top: 25px;
        color: #ff9999;
        font-weight: bold;
    }}
    </style>
    """, unsafe_allow_html=True)

st.title("⚽ Footy Universal Predictor")

DATA_FOLDER = "leagues_data"
LEAGUE_NAMES = {
    "E0.csv": "English Premier League",
    "E1.csv": "English Championship",
    "E2.csv": "English League 1",
    "E3.csv": "English League 2",
    "EC.csv": "English Conference",
    "AUT.csv": "Austrian League",
    "B1.csv": "Belgian Pro League",
    "D1.csv": "German Bundesliga",
    "D2.csv": "German 2. Bundesliga",
    "F1.csv": "French Ligue 1",
    "F2.csv": "French Ligue 2",
    "I1.csv": "Italian Serie A",
    "I2.csv": "Italian Serie B",
    "N1.csv": "Dutch Eredivisie",
    "P1.csv": "Portuguese Primeira Liga",
    "POL.csv": "Polish Ekstraklasa",
    "ROU.csv": "Romanian Liga 1",
    "RUS.csv": "Russian Premier League",
    "SC0.csv": "Scottish Premiership",
    "SC1.csv": "Scottish Championship",
    "SC2.csv": "Scottish League 1",
    "SC3.csv": "Scottish League 2",
    "SP1.csv": "Spanish La Liga",
    "SP2.csv": "Spanish Segunda Division",
    "T1.csv": "Turkish Super Lig",
    "USA.csv": "MLS (USA)",
    "MEX.csv": "Mexico Liga MX",
    "G1.csv": "Greek Super League",
    "NOR.csv": "Norway Eliteserien",
    "JPN.csv": "Japan J1 League",
    "IRL.csv": "Ireland Premiere Division",
    "DNK.csv": "Denmark Super League",
    "SWZ.csv": "Switzerland Super League",
    "BRA.csv": "Brasileiro Serie A",
    "ARG.csv": "Argentina Primera League",
    "CHN.csv": "Chinese Super League",
    "FIN.csv": "Finland League",
    "SWE.csv": "Sweden League",
}

# --- 2. THE UNIVERSAL MAPPER ---
def get_column_mapping(df):
    cols = list(df.columns)
    mapping = {}
    mapping['home_team'] = next((c for c in cols if c in ['home_team_name', 'HomeTeam', 'Home', 'home']), None)
    mapping['away_team'] = next((c for c in cols if c in ['away_team_name', 'AwayTeam', 'Away', 'away']), None)
    h_goal_col = next((c for c in cols if c in ['home_team_goal_count', 'FTHG', 'HG', 'fulltime_home_goals']), None)
    a_goal_col = next((c for c in cols if c in ['away_team_goal_count', 'FTAG', 'AG', 'fulltime_away_goals']), None)
    
    if h_goal_col and a_goal_col:
        mapping['home_goals'] = h_goal_col
        mapping['away_goals'] = a_goal_col
        mapping['needs_split'] = False
    else:
        score_col = next((c for c in cols if c in ['Score', 'Result', 'score']), None)
        if score_col:
            mapping['score_col'] = score_col
            mapping['needs_split'] = True
    return mapping

def process_data(df, mapping):
    if 'status' in df.columns:
        df = df[df['status'] == 'complete']
    elif 'FTR' in df.columns:
        df = df.dropna(subset=['FTR'])
    if mapping.get('needs_split'):
        df = df.dropna(subset=[mapping['score_col']])
        score_split = df[mapping['score_col']].str.replace('–', '-').str.replace(' ', '').str.split('-', expand=True)
        df['home_goals_extracted'] = pd.to_numeric(score_split[0], errors='coerce')
        df['away_goals_extracted'] = pd.to_numeric(score_split[1], errors='coerce')
        mapping['home_goals'] = 'home_goals_extracted'
        mapping['away_goals'] = 'away_goals_extracted'
    return df.dropna(subset=[mapping['home_goals'], mapping['away_goals']])

def get_form(df, team, mapping):
    h_col, a_col = mapping['home_team'], mapping['away_team']
    hg_col, ag_col = mapping['home_goals'], mapping['away_goals']
    matches = df[(df[h_col] == team) | (df[a_col] == team)].tail(5)
    form = []
    for _, row in matches.iterrows():
        is_home = row[h_col] == team
        gf, ga = (row[hg_col], row[ag_col]) if is_home else (row[ag_col], row[hg_col])
        if gf > ga: form.append("✅")
        elif gf == ga: form.append("➖")
        else: form.append("❌")
    return "".join(form)

with st.sidebar:
    st.markdown("### League Selection")

# --- 3. MAIN APP LOGIC ---
if not os.path.exists(DATA_FOLDER): os.makedirs(DATA_FOLDER)
available_files = [f for f in os.listdir(DATA_FOLDER) if f.endswith('.csv')]

if not available_files:
    st.warning(f"Please drop your CSV files into the '{DATA_FOLDER}' folder.")
else:
    file_to_show = {f: LEAGUE_NAMES.get(f, f) for f in available_files}
    selected_display = st.sidebar.selectbox("Select Competition", list(file_to_show.values()))
    selected_file = [k for k, v in file_to_show.items() if v == selected_display][0]
    
    raw_df = pd.read_csv(os.path.join(DATA_FOLDER, selected_file))
    col_map = get_column_mapping(raw_df)
    
    if col_map.get('home_team'):
        df = process_data(raw_df, col_map)
        h_col, a_col = col_map['home_team'], col_map['away_team']
        hg_col, ag_col = col_map['home_goals'], col_map['away_goals']
        
        teams = sorted(df[h_col].unique())
        c1, c2 = st.columns(2)
        with c1:
            home_t = st.selectbox("🏠 Home Team", teams, index=teams.index("Arsenal") if "Arsenal" in teams else 0)
            st.write(f"Form: {get_form(df, home_t, col_map)}")
        with c2:
            away_t = st.selectbox("🚀 Away Team", teams, index=1)
            st.write(f"Form: {get_form(df, away_t, col_map)}")

        if st.button("Run Footy Analysis"):
            avg_h_l, avg_a_l = df[hg_col].mean(), df[ag_col].mean()
            
            def stats(t):
                h_data, a_data = df[df[h_col]==t], df[df[a_col]==t]
                return h_data[hg_col].mean()/avg_h_l, h_data[ag_col].mean()/avg_a_l, \
                       a_data[ag_col].mean()/avg_a_l, a_data[hg_col].mean()/avg_h_l

            ha, hd, _, _ = stats(home_t)
            _, _, aa, ad = stats(away_t)
            exp_h, exp_a = ha * ad * avg_h_l, aa * hd * avg_a_l
            matrix = np.outer(poisson.pmf(range(7), exp_h), poisson.pmf(range(7), exp_a))

            t1, t2, t3 = st.tabs(["Main Markets", "HT Analysis", "Handicap & Matrix"])
            
            with t1:
                r1, r2, r3 = st.columns(3)
                r1.metric("Home Win", f"{np.sum(np.tril(matrix, -1)):.1%}")
                r2.metric("Draw", f"{np.sum(np.diag(matrix)):.1%}")
                r3.metric("Away Win", f"{np.sum(np.triu(matrix, 1)):.1%}")
                st.divider()
                b1, b2, b3 = st.columns(3)
                with b1:
                    o25 = 1 - np.sum([matrix[i,j] for i in range(7) for j in range(7) if i+j < 2.5])
                    st.info(f"**Over 2.5 Goals:** {o25:.1%}")
                with b2:
                    btts = 1 - (matrix[0,:].sum() + matrix[:,0].sum() - matrix[0,0])
                    st.info(f"**BTTS (Yes):** {btts:.1%}")
                with b3:
                    st.success(f"**Projected Score:** {exp_h:.1f} - {exp_a:.1f}")

            with t2:
                exp_h_1h, exp_a_1h = exp_h * 0.45, exp_a * 0.45
                matrix_1h = np.outer(poisson.pmf(range(4), exp_h_1h), poisson.pmf(range(4), exp_a_1h))
                u15_1h = np.sum([matrix_1h[i,j] for i in range(4) for j in range(4) if i+j < 1.5])
                st.write(f"**Prob. 1H Under 1.5 Goals:** {u15_1h:.1%}")

            with t3:
                h15 = np.sum([matrix[i,j] for i in range(7) for j in range(7) if i - j > 1.5])
                st.warning(f"**Home -1.5 Handicap:** {h15:.1%} chance")
                fig, ax = plt.subplots(figsize=(10, 5))
                sns.heatmap(matrix[:6,:6], annot=True, fmt=".1%", cmap="YlGnBu")
                plt.xlabel(f"Away: {away_t}"); plt.ylabel(f"Home: {home_t}")
                st.pyplot(fig)



st.divider()
st.markdown('<div class="footer-warning">⚠️ **RESPONSIBLE GAMING WARNING:** This tool provides mathematical probabilities based on historical averages and Poisson distribution. It does not guarantee results. Betting involves significant risk of financial loss. Please gamble responsibly and only with money you can afford to lose.</div>', unsafe_allow_html=True)
st.caption("Footy Prediction App V1 | Universal Predictor | Poisson Base Predictions | Secure Analytics - 2026")