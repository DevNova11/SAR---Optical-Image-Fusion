# The web app and its API without torch: every saved score, the three demo sites, the Gaussian fill and the rule-based
# screening. The trained models need torch: install requirements-lock.txt instead. Build web/ first (npm run build): the
# image takes web/dist as it finds it. The pins need Python 3.12 or newer.
FROM python:3.14-slim
WORKDIR /app
ENV HOST=0.0.0.0
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
