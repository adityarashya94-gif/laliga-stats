from flask import Flask, jsonify, render_template, request
import pandas as pd

app = Flask(__name__)

# Load & filter La Liga
df_raw = pd.read_csv("players_data_light-2024_2025.csv")
df = df_raw[df_raw['Comp'] == 'es La Liga'].copy()

# Ambil posisi utama (karakter pertama sebelum koma)
df['PosMain'] = df['Pos'].str.split(',').str[0]
df['Age'] = df['Age'].fillna(0).astype(int)
df['Nation'] = df['Nation'].fillna('').str.split(' ').str[-1]

COLS = ['Player','Squad','PosMain','Age','Nation','MP','Min','Gls','Ast','G+A','xG','xAG','SoT']

@app.route('/')
def index():
    squads = sorted(df['Squad'].unique().tolist())
    positions = sorted(df['PosMain'].unique().tolist())
    return render_template('index.html', squads=squads, positions=positions)

@app.route('/api/players')
def api_players():
    squad = request.args.get('squad', '')
    pos   = request.args.get('pos', '')
    search = request.args.get('search', '').lower()

    filtered = df.copy()
    if squad:
        filtered = filtered[filtered['Squad'] == squad]
    if pos:
        filtered = filtered[filtered['PosMain'] == pos]
    if search:
        filtered = filtered[filtered['Player'].str.lower().str.contains(search)]

    result = filtered[COLS].sort_values('Gls', ascending=False).head(100)
    return jsonify(result.fillna(0).to_dict(orient='records'))

@app.route('/api/top_scorers')
def api_top_scorers():
    top = df.nlargest(10, 'Gls')[['Player','Squad','Gls']]
    return jsonify(top.to_dict(orient='records'))

@app.route('/api/top_assists')
def api_top_assists():
    top = df.nlargest(10, 'Ast')[['Player','Squad','Ast']]
    return jsonify(top.to_dict(orient='records'))

@app.route('/api/top_sot')
def api_top_sot():
    top = df.nlargest(10, 'SoT')[['Player','Squad','SoT']]
    return jsonify(top.to_dict(orient='records'))

@app.route('/api/position_dist')
def api_position_dist():
    dist = df['PosMain'].value_counts().reset_index()
    dist.columns = ['position','count']
    return jsonify(dist.to_dict(orient='records'))

@app.route('/api/xg_vs_gls')
def api_xg_vs_gls():
    scatter = df[df['MP'] >= 5][['Player','Squad','PosMain','xG','Gls','Min']].copy()
    return jsonify(scatter.fillna(0).to_dict(orient='records'))

@app.route('/api/club_goals')
def api_club_goals():
    club = df.groupby('Squad')['Gls'].sum().reset_index()
    club = club.sort_values('Gls', ascending=False)
    return jsonify(club.to_dict(orient='records'))

@app.route('/api/summary')
def api_summary():
    return jsonify({
        'total_players': int(len(df)),
        'total_goals': int(df['Gls'].sum()),
        'total_assists': int(df['Ast'].sum()),
        'total_clubs': int(df['Squad'].nunique()),
        'top_scorer': df.loc[df['Gls'].idxmax(), 'Player'],
        'top_scorer_goals': int(df['Gls'].max()),
        'top_assister': df.loc[df['Ast'].idxmax(), 'Player'],
        'top_assister_ast': int(df['Ast'].max()),
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
