# Currency Converter Flask App

A modern web application for currency conversion between INR and USD, powered by AI agents and built with Flask.

## Features

- 🚀 **AI-Powered Conversion**: Uses LangChain agents with Google's Gemini AI for intelligent currency conversion
- 💱 **Real-time Exchange Rates**: Fetches live exchange rates from ExchangeRate-API
- 📊 **Conversion History**: Stores all conversion requests in a database with timestamps
- 🎨 **Modern UI**: Beautiful, responsive interface with smooth animations
- 🔄 **Real-time Updates**: Shows agent observations and conversion process
- 📱 **Mobile Friendly**: Fully responsive design

## Tech Stack

- **Backend**: Flask, SQLAlchemy
- **AI**: LangChain, Google Generative AI (Gemini)
- **Database**: PostgreSQL (production), SQLite (development)
- **Frontend**: HTML5, CSS3, JavaScript
- **Deployment**: Render.com

## Local Development

### Prerequisites

- Python 3.11+
- Google API Key for Gemini AI

### Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd currency-converter
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` and add your Google API key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## Deployment on Render

### Method 1: Using render.yaml (Recommended)

1. **Push your code to GitHub**
2. **Connect to Render**
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file

3. **Set Environment Variables**
   - In Render dashboard, go to your service
   - Navigate to "Environment" tab
   - Add `GOOGLE_API_KEY` with your actual API key

### Method 2: Manual Setup

1. **Create a Web Service**
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Build Settings**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

3. **Add Environment Variables**
   - `GOOGLE_API_KEY`: Your Google API key
   - `DATABASE_URL`: Will be automatically provided by Render

4. **Create Database (Optional)**
   - Go to "New +" → "PostgreSQL"
   - Choose "Free" plan
   - Connect it to your web service

### Environment Variables for Production

- `GOOGLE_API_KEY`: Your Google Generative AI API key
- `DATABASE_URL`: PostgreSQL connection string (auto-provided by Render)
- `FLASK_ENV`: Set to `production`

## API Endpoints

- `GET /`: Main application interface
- `POST /convert`: Convert currency
  ```json
  {
    "from_currency": "INR",
    "to_currency": "USD", 
    "amount": 100
  }
  ```
- `GET /history`: Get conversion history
- `GET /health`: Health check endpoint

## Database Schema

The application uses a `ConversionRequest` model with the following fields:

- `id`: Primary key
- `from_currency`: Source currency (INR/USD)
- `to_currency`: Target currency (INR/USD)
- `amount`: Amount to convert
- `converted_amount`: Result after conversion
- `conversion_rate`: Exchange rate used
- `timestamp`: When conversion was made
- `agent_observations`: AI agent's reasoning process

## Troubleshooting

### Common Issues

1. **Google API Key Error**
   - Ensure your `GOOGLE_API_KEY` is correctly set
   - Verify the API key has access to Gemini AI

2. **Database Connection Issues**
   - Check if `DATABASE_URL` is properly configured
   - For local development, ensure SQLite file permissions

3. **Exchange Rate API Issues**
   - The app uses a free API key that may have rate limits
   - Consider getting your own API key from [ExchangeRate-API](https://exchangerate-api.com)

### Local Development Issues

- Make sure Python 3.11+ is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify your `.env` file has the correct API key

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For issues and questions:
- Check the troubleshooting section above
- Open an issue on GitHub
- Contact the development team
