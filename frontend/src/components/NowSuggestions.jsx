import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Clock, MapPin, Navigation as NavIcon, Star, AlertTriangle, ThumbsUp, ThumbsDown } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const NowSuggestions = ({ user, token }) => {
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [currentTime, setCurrentTime] = useState(new Date());

  useEffect(() => {
    fetchSuggestions();
    const interval = setInterval(() => setCurrentTime(new Date()), 60000);
    return () => clearInterval(interval);
  }, []);

  const fetchSuggestions = async () => {
    if (!user.current_stay) return;
    
    setLoading(true);
    try {
      const response = await axios.post(
        `${API}/suggestion/now`,
        {
          user_id: user.user_id,
          latitude: user.current_stay.latitude,
          longitude: user.current_stay.longitude,
          city: user.current_stay.city,
          area: user.current_stay.area,
          timestamp: new Date().toISOString()
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setSuggestions(response.data);
    } catch (error) {
      console.error('Failed to fetch suggestions:', error);
      toast.error('Failed to load suggestions');
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (suggestionId, itemId, feedback) => {
    try {
      await axios.post(
        `${API}/feedback`,
        {
          user_id: user.user_id,
          suggestion_id: suggestionId,
          item_id: itemId,
          feedback
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Feedback recorded');
    } catch (error) {
      console.error('Feedback error:', error);
    }
  };

  const getTimeOfDay = () => {
    const hour = currentTime.getHours();
    if (hour >= 5 && hour < 12) return 'morning';
    if (hour >= 12 && hour < 17) return 'afternoon';
    if (hour >= 17 && hour < 21) return 'evening';
    return 'night';
  };

  const getGreeting = () => {
    const timeOfDay = getTimeOfDay();
    const greetings = {
      morning: '☀️ Good Morning',
      afternoon: '🌞 Good Afternoon',
      evening: '🌆 Good Evening',
      night: '🌙 Good Night'
    };
    return greetings[timeOfDay];
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto p-4">
        <div className="flex items-center justify-center h-64">
          <div className="loading-spinner"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto p-4 pb-24" data-testid="now-suggestions-container">
      {/* Header */}
      <div className="mb-8 fade-in">
        <h1 className="text-3xl sm:text-4xl font-bold mb-2">{getGreeting()}, {user.name}!</h1>
        <p className="text-lg text-gray-600 flex items-center gap-2">
          <MapPin className="w-5 h-5" />
          {user.current_stay.area}, {user.current_stay.city}
          <Clock className="w-5 h-5 ml-4" />
          {currentTime.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>

      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">What to do right now</h2>
        <button
          onClick={fetchSuggestions}
          data-testid="refresh-suggestions-button"
          className="btn-secondary"
        >
          Refresh
        </button>
      </div>

      {suggestions.length === 0 ? (
        <div className="glass-card rounded-2xl p-12 text-center">
          <p className="text-gray-600 text-lg">No suggestions available at this time. Try refreshing!</p>
        </div>
      ) : (
        <div className="grid gap-6">
          {suggestions.map((suggestion, index) => (
            <div
              key={suggestion.suggestion_id}
              data-testid={`suggestion-card-${index}`}
              className={`glass-card rounded-2xl p-6 hover-lift ${
                index === 0 ? 'border-2 border-blue-500 pulse-glow' : ''
              }`}
            >
              <div className="flex justify-between items-start mb-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    {index === 0 && (
                      <span className="px-3 py-1 bg-blue-600 text-white text-xs font-bold rounded-full">
                        TOP PICK
                      </span>
                    )}
                    <span className="px-3 py-1 bg-gray-100 text-gray-700 text-xs font-semibold rounded-full capitalize">
                      {suggestion.type}
                    </span>
                  </div>
                  <h3 className="text-2xl font-bold mb-2" data-testid={`suggestion-name-${index}`}>
                    {suggestion.name}
                  </h3>
                  <p className="text-gray-600 mb-3">{suggestion.description}</p>
                  
                  {index === 0 && suggestion.reasoning && (
                    <div className="bg-blue-50 border-l-4 border-blue-600 p-4 rounded-lg mb-4">
                      <p className="text-blue-900 font-medium">
                        {suggestion.reasoning}
                      </p>
                    </div>
                  )}
                </div>
              </div>

              {/* Tags */}
              <div className="flex flex-wrap gap-2 mb-4">
                <span className="tag">
                  <Star className="w-3 h-3 inline mr-1" />
                  Score: {suggestion.score.toFixed(1)}/100
                </span>
                <span className="tag">
                  <NavIcon className="w-3 h-3 inline mr-1" />
                  {suggestion.travel_time_minutes} min away
                </span>
                <span className="tag capitalize">
                  {suggestion.category}
                </span>
              </div>

              {/* Risk flags */}
              {suggestion.risk_flags.length > 0 && (
                <div className="flex flex-wrap gap-2 mb-4">
                  {suggestion.risk_flags.map((flag, i) => (
                    <span key={i} className="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-medium rounded-full flex items-center gap-1">
                      <AlertTriangle className="w-3 h-3" />
                      {flag.replace('_', ' ')}
                    </span>
                  ))}
                </div>
              )}

              {/* Actions */}
              <div className="flex gap-3">
                <button
                  onClick={() => handleFeedback(suggestion.suggestion_id, suggestion.item_id, 'like')}
                  data-testid={`like-button-${index}`}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-green-50 text-green-700 hover:bg-green-100 font-medium"
                >
                  <ThumbsUp className="w-4 h-4" />
                  Interested
                </button>
                <button
                  onClick={() => handleFeedback(suggestion.suggestion_id, suggestion.item_id, 'dislike')}
                  data-testid={`dislike-button-${index}`}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gray-50 text-gray-700 hover:bg-gray-100 font-medium"
                >
                  <ThumbsDown className="w-4 h-4" />
                  Not for me
                </button>
                <a
                  href={`https://www.google.com/maps/dir/?api=1&destination=${suggestion.latitude},${suggestion.longitude}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  data-testid={`directions-link-${index}`}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-50 text-blue-700 hover:bg-blue-100 font-medium"
                >
                  <NavIcon className="w-4 h-4" />
                  Directions
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default NowSuggestions;