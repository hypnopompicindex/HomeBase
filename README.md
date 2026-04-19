# HomeBase: MLB Team and Player Stats Application

HomeBase is a Django-based web application that displays MLB news, standings, team rosters, and player statistics using the MLB StatsAPI.

## Features

- **Landing Page**: View divisional standings, recent MLB news, and statistical leaders.
- **Standings**: Detailed divisional standings including home/away win percentages and more.
- **Team Pages**: View team rosters and team-specific news feeds.
- **Player Pages**: Detailed biographical information, career statistics, and recent game logs.
- **Leaderboards**: Statistical leaders across multiple hitting and pitching categories.

## Prerequisites

- Python 3.10 or higher
- [Optional] Virtual environment tool (e.g., `venv` or `conda`)

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd HomeBase
   ```

2. **Create and activate a virtual environment (recommended)**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Environment Variables**:
   Copy the example environment file and update it with your settings:
   ```bash
   cp .env.example .env
   ```
   *Note: On the production server, make sure to set `DEBUG=False` and add your droplet's IP or domain to `ALLOWED_HOSTS` in the `.env` file.*

## Running the Application

1. **Apply Migrations**:
   Before running the server for the first time, ensure the database schema is up to date.
   ```bash
   python manage.py migrate
   ```

2. **Start the Development Server**:
   ```bash
   python manage.py runserver
   ```

3. **Access the App**:
   Open your web browser and navigate to `http://127.0.0.1:8000/`.

## Project Structure

- `core/`: Main application logic and home/landing views.
- `teams/`: Team-related views and data handling.
- `players/`: Player profiles and biographical data.
- `stats/`: Statistical leaderboards and calculations.
- `homebase/`: Project configuration and settings.
- `templates/`: HTML templates for the frontend.
- `static/`: CSS and other static assets.

## Data Sources

- **MLB StatsAPI**: Primary source for all team, player, and statistical data.
- **MLB RSS Feed**: Source for the latest baseball news.

---
*Developed as part of the HomeBase project.*
