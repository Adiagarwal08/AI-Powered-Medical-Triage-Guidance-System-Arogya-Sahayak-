# 🌐 Web App Usage Guide

## Running the Web App

### Prerequisites
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure your `.env` file is configured with:
   - `OPENAI_API_KEY` (or use `LLM_PROVIDER=google` for Google Gemini)

### Starting the Web App

Run the following command in your terminal:

```bash
streamlit run app.py
```

The app will automatically open in your default web browser at `http://localhost:8501`

### Features

1. **Symptom Input**: Enter your symptoms in the text area
2. **Location Input** (optional): 
   - Enter coordinates as `lat,lng` (e.g., `28.6139,77.2090`)
   - Or enter a city name (e.g., `Delhi, India`)
   - If not provided, default location (Delhi) will be used
3. **Results Display**:
   - **Emergency Alerts**: Shown prominently in red if emergency is detected
   - **Medical Guidance**: Full markdown report with recommendations
   - **Triage Details**: Expandable sections with assessment details
   - **Nearby Facilities**: List of recommended medical facilities
4. **Download**: Download the report as a markdown file

### Usage Tips

- Provide detailed symptom descriptions for better triage accuracy
- Location input helps find nearby medical facilities
- Use the sidebar to check API configuration status
- Reports can be downloaded for future reference

### Troubleshooting

If you encounter errors:
1. Check that all dependencies are installed: `pip install -r requirements.txt`
2. Verify your `.env` file is properly configured
3. Check the console/terminal for error messages
4. Ensure your API key has sufficient credits/quota

### Stopping the App

Press `Ctrl+C` in the terminal where Streamlit is running.

