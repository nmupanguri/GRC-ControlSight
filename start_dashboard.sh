#!/bin/bash
# ControlSight Dashboard Startup Script

echo "🚀 Starting ControlSight Dashboard..."
echo ""
echo "This will start the Streamlit web application."
echo "The dashboard will open at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server."
echo ""

cd /home/kelvin/Documents/GRC-ControlSight
conda run -n grc streamlit run app/Home.py --server.headless=false
