# Parking System Frontend

A modern React + Vite frontend for the Parking System application.

## Features

- 🎨 Modern UI with Tailwind CSS
- 📱 Responsive design
- 🔄 Real-time updates via WebSocket
- 📊 Dashboard with statistics
- 🚗 Car management
- 👥 User management
- 🅿️ Parking zones and places management
- 📅 Event tracking
- 💳 Payment management

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool
- **React Router** - Routing
- **Axios** - HTTP client
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **date-fns** - Date formatting

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- Backend API running on `http://localhost:8000`

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
yarn install
# or
pnpm install
```

### Development

Start the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

The app will be available at `http://localhost:3000`

### Build

Build for production:

```bash
npm run build
# or
yarn build
# or
pnpm build
```

The built files will be in the `dist` directory.

### Preview Production Build

Preview the production build:

```bash
npm run preview
# or
yarn preview
# or
pnpm preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/      # Reusable UI components
│   │   ├── Layout.jsx   # Main layout with sidebar
│   │   ├── Card.jsx     # Card component
│   │   └── Button.jsx   # Button component
│   ├── pages/           # Page components
│   │   ├── Dashboard.jsx
│   │   ├── Zones.jsx
│   │   ├── Places.jsx
│   │   ├── Events.jsx
│   │   ├── Payments.jsx
│   │   ├── Cars.jsx
│   │   └── Users.jsx
│   ├── services/         # API and WebSocket services
│   │   ├── api.js       # REST API client
│   │   └── websocket.js # WebSocket service
│   ├── utils/           # Utility functions
│   │   └── format.js    # Formatting helpers
│   ├── App.jsx          # Main app component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## Configuration

### API URL

The API URL can be configured via environment variable:

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000/api
```

If not set, it defaults to `http://localhost:8000/api`.

## Features Overview

### Dashboard
- Overview statistics (zones, places, active events, revenue)
- Recent parking events
- Quick access to all sections

### Zones
- View all parking zones
- Zone details (capacity, hourly rate, address)
- Create, edit, and delete zones

### Places
- View parking places
- Filter by zone
- Place details (type, reserved status, handicap accessible)

### Events
- View all parking events
- Filter by user or place
- Event details (entry/exit times, duration, status)

### Payments
- View payment transactions
- Process pending payments
- Payment status tracking

### Cars
- View registered vehicles
- Car details (license plate, make, model, color, year)
- Manage car registrations

### Users
- View system users
- User details (contact info, role, status)
- User management

## WebSocket Integration

The frontend includes WebSocket support for real-time updates. The WebSocket service is available in `src/services/websocket.js` and can be used to connect to camera and sensor endpoints for live updates.

## Styling

The app uses Tailwind CSS for styling. The color scheme is customizable via `tailwind.config.js`. The primary color is set to blue (primary-600).

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

Same as the main project.

