# Police Strategy Documents Dashboard

An interactive web dashboard for analyzing police strategy documents scraped from various law enforcement websites.

## Features

- Interactive bar chart visualization of search results and downloaded attachments
- Sortable by total search results or number of strategy-related attachments
- Real-time data processing from JSONL files
- Clean, responsive design using Plotly Dash

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Navigate to the project directory:
```bash
cd police_dashboard
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

#### Option 1: With Real Data

If you have the `scraped_Google Search_metadata` folder in the parent directory:

```bash
python app.py
```

#### Option 2: With Sample Data (for testing)

If you want to test with sample data first:

```bash
# Generate sample data
python generate_sample_data.py

# Run the app
python app.py
```

The application will be available at `http://localhost:8050`

### Project Structure

```
police_dashboard/
├── app.py                    # Main Dash application
├── requirements.txt          # Python dependencies
├── generate_sample_data.py   # Sample data generator for testing
└── README.md                # This file

../scraped_Google Search_metadata/  # Data directory (in parent folder)
└── *.jsonl                        # JSONL files with scraped data
```

### Data Format

The application expects JSONL files in the `scraped_Google Search_metadata` directory. Each line should be a JSON object with the following structure:

```json
{
  "title": "Document title",
  "url": "https://example.com",
  "attachments": [
    {
      "title": "Strategy document name",
      "url": "https://example.com/doc.pdf",
      "type": "PDF"
    }
  ]
}
```

### Deployment

This app is ready for deployment to platforms like Heroku. The `server` variable is already exposed in `app.py` for WSGI servers like Gunicorn.

### Troubleshooting

- **No data displayed**: Check that the `scraped_Google Search_metadata` folder exists in the parent directory
- **Import errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`
- **Permission errors**: Make sure you have read access to the data files