# AI Data Analyst Agent

A powerful, customizable AI-powered data analysis tool built with LangChain, Google Gemini, and Streamlit. Upload your datasets, ask questions in natural language, and get instant insights with visualizations.

## Features

- 📊 **Interactive Data Analysis**: Ask questions in natural language about your data
- 🔄 **Customizable Datasets**: Upload CSV or Excel files or use the default sample dataset
- 💾 **Short Memory Management**: Session memory with automatic 1-hour refresh
- 📈 **Automatic Visualizations**: Time series, distributions, and correlation charts
- 🤖 **AI-Powered Insights**: Powered by Google Gemini 2.0 Flash
- 🎯 **Smart Suggestions**: Follow-up questions to deepen your analysis

## Installation

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
```

3. **Activate the virtual environment**:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Set up your Google API Key**:
   - Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a `.env` file in the project root:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

## Usage

### Streamlit Web App (Recommended)

Run the Streamlit application:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

**Features:**
- Upload CSV/Excel files via the sidebar
- Ask questions about your data
- View charts and insights
- Chat history with 1-hour memory refresh
- Example questions to get started

### Command Line Interface

Run the CLI version:
```bash
python main.py
```

Type your questions and press Enter. Type 'exit' to quit.

## Example Questions

- "What columns are in this dataset?"
- "What's the average price?"
- "Show me properties with price > 500000"
- "Average price by property type"
- "Price trend over time"
- "Distribution of bedrooms"
- "Correlation between price and bedrooms"

## Project Structure

```
AI Data Analyst Agent/
├── app.py              # Streamlit web application
├── main.py             # CLI interface
├── tools.py            # Data analysis tools (LangChain tools)
├── schema.py           # Output schema and system prompts
├── memory_manager.py   # Session memory management
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── data/               # Dataset storage
│   └── raw_sales.csv   # Sample dataset
├── charts/             # Generated chart images
└── logs/               # Analysis logs
```

## Available Tools

The AI agent has access to these tools:

1. **load_dataset(path)** - Load CSV/Excel files
2. **list_columns()** - Get all column names
3. **describe_data()** - Dataset summary and statistics
4. **query_data(expression)** - Filter data with pandas queries
5. **quick_stats(column, metric)** - Calculate statistics (sum, avg, min, max, etc.)
6. **groupby_agg(group_by, agg_column, agg_func)** - Group and aggregate data
7. **plot_timeseries(column, date_column)** - Create time series charts
8. **plot_distribution(column)** - Create distribution/histogram charts
9. **correlation_matrix(columns)** - Calculate correlations
10. **value_counts(column, top_n)** - Get frequency counts
11. **save_log(text)** - Save analysis logs

## Memory Management

- **Session-based**: Each user session maintains its own chat history
- **1-hour refresh**: Sessions automatically reset after 1 hour
- **Limited context**: Last 20 messages kept to prevent context overflow
- **Manual reset**: Clear chat history anytime via sidebar button

## Customization

### Adding New Tools

1. Add your function to `tools.py` with the `@tool` decorator
2. Add it to the `tools` list at the bottom of `tools.py`
3. Update `SYSTEM_PROMPT` in `schema.py` to document the new tool

### Changing Memory Duration

Edit `memory_manager.py`:
```python
SessionMemory(max_age_seconds=7200)  # 2 hours instead of 1
```

### Customizing Prompts

Edit `SYSTEM_PROMPT` in `schema.py` to change the AI's behavior and instructions.

## Troubleshooting

### "GOOGLE_API_KEY not found"
- Make sure you have a `.env` file with your API key
- Check that `python-dotenv` is installed

### "No dataset loaded"
- Upload a CSV/Excel file via the sidebar
- Or ensure `data/raw_sales.csv` exists for the default dataset

### Charts not displaying
- Check that the `charts/` directory exists and is writable
- Verify matplotlib is properly installed

## Requirements

- Python 3.8+
- Google Gemini API key
- See `requirements.txt` for full dependency list

## License

This project is provided as-is for educational and demonstration purposes.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
