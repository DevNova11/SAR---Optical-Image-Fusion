from flask import Flask, jsonify
from config import Config
from backend.api.routes import api
from backend.api.web_routes import web_api, web_ui

app = Flask(__name__)
app.config.from_object(Config)
app.register_blueprint(api)
app.register_blueprint(web_api)  # JSON/PNG API of the web app (docs/webapp.md)
app.register_blueprint(web_ui)   # the built web app (web/dist) at /app/

@app.route('/')
def index():
    # The web app lives at /app/ once built (cd web && npm run build), or on the Vite dev
    # server (npm run dev). The Streamlit dashboard (dashboard/Home.py) still works as before.
    return jsonify({
        'service': 'CRCD-Net backend API',
        'ui': 'Web app: /app/ (after `npm run build` in web/) or `npm run dev` in web/. '
              'Streamlit dashboard: streamlit run dashboard/Home.py',
        'endpoints': ['/api/health', '/api/analysis', '/api/analysis/<id>', '/api/analysis/history',
                      '/api/web/meta', '/api/web/aois', '/api/web/layer/<aoi>/<date>/<layer>.png',
                      '/api/web/compare', '/api/web/change', '/api/web/results'],
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
