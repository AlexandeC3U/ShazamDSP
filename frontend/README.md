# Shazam Clone Frontend

A modern, responsive React application for music recognition with a beautiful UI built using TypeScript, Tailwind CSS, and Framer Motion.

## Features

- 🎵 **Audio Recognition**: Record or upload audio files for song identification
- 📚 **Song Library**: Browse and manage indexed songs with search and filtering
- 📊 **Real-time Statistics**: View system metrics and performance data
- 🎨 **Beautiful UI**: Modern glass-morphism design with smooth animations
- 📱 **Responsive**: Works perfectly on desktop, tablet, and mobile devices
- 🔊 **Audio Visualization**: Real-time frequency spectrum and waveform display
- ⚡ **Fast Performance**: Optimized with React hooks and efficient state management

## Technology Stack

- **React 18** with TypeScript for type safety
- **Tailwind CSS** for utility-first styling
- **Framer Motion** for smooth animations
- **Lucide React** for beautiful icons
- **React Dropzone** for file uploads
- **Recharts** for data visualization
- **Axios** for API communication
- **React Hot Toast** for notifications

## Getting Started

### Prerequisites

- Node.js 16+ and npm/yarn
- Backend API running on `http://localhost:8000`

### Installation

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Configure environment:**
   Create a `.env` file in the frontend directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000/api
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

4. **Open your browser:**
   Navigate to `http://localhost:3000`

## Project Structure

```
src/
├── components/          # React components
│   ├── AudioRecognition.tsx    # Main recognition interface
│   ├── AudioVisualizer.tsx     # Real-time audio visualization
│   ├── RecognitionResult.tsx   # Display recognition results
│   ├── SongLibrary.tsx         # Browse and manage songs
│   ├── Statistics.tsx          # System statistics dashboard
│   └── ...
├── hooks/               # Custom React hooks
│   ├── useAudioRecorder.ts     # Audio recording functionality
│   ├── useApi.ts              # API integration hooks
│   └── ...
├── utils/               # Utility functions
│   ├── api.ts          # API service layer
│   ├── audio.ts        # Audio processing utilities
│   └── ...
├── types/               # TypeScript type definitions
└── App.tsx             # Main application component
```

## Key Components

### AudioRecognition
The main interface for music recognition with two modes:
- **Record Mode**: Real-time audio recording with visualization
- **Upload Mode**: File upload with drag-and-drop support

### AudioVisualizer
Real-time visualization of audio data including:
- Waveform display
- Frequency spectrum analysis
- Peak detection indicators

### SongLibrary
Complete song management interface with:
- Search and filtering capabilities
- Song upload modal
- Bulk operations support

### Statistics
Comprehensive system monitoring with:
- Real-time metrics
- Interactive charts
- System health indicators

## API Integration

The frontend communicates with the Python FastAPI backend through:

- **POST /api/recognize** - Song recognition
- **POST /api/index** - Add new songs
- **GET /api/songs** - Retrieve song library
- **GET /api/stats** - System statistics
- **DELETE /api/songs/{id}** - Remove songs

## Audio Features

### Web Audio API Integration
- Real-time audio recording
- Frequency analysis
- Waveform visualization
- Peak detection

### File Support
- MP3, WAV, FLAC, OGG formats
- Drag-and-drop upload
- File validation and preview
- Progress indicators

## Styling & Design

### Design System
- **Glass-morphism**: Translucent cards with backdrop blur
- **Gradient Themes**: Dynamic color schemes
- **Responsive Grid**: Mobile-first approach
- **Dark Theme**: Easy on the eyes for extended use

### Animation System
- **Page Transitions**: Smooth route changes
- **Micro-interactions**: Button hovers and clicks
- **Loading States**: Skeleton screens and spinners
- **Data Visualization**: Animated charts and graphs

## Performance Optimizations

- **Code Splitting**: Lazy-loaded components
- **Memoization**: React.memo for expensive components
- **Debounced Search**: Reduced API calls
- **Efficient Re-renders**: Optimized state management

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

*Note: Web Audio API features require HTTPS in production*

## Build & Deployment

### Development Build
```bash
npm start
```

### Production Build
```bash
npm run build
```

### Docker Deployment
```bash
docker build -t shazam-frontend .
docker run -p 3000:3000 shazam-frontend
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. See the main README for more details.

---

Built with ❤️ for music lovers and developers alike.