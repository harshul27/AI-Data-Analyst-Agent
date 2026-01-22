#!/bin/bash
echo "Starting AI Data Analyst Streamlit App..."
echo ""
echo "Make sure you have:"
echo "1. Created a .env file with your GOOGLE_API_KEY"
echo "2. Activated your virtual environment"
echo "3. Installed all requirements (pip install -r requirements.txt)"
echo ""
read -p "Press enter to continue..."
streamlit run app.py
