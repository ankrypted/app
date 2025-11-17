import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import '@/App.css';

// Import components
import Auth from '@/components/Auth';
import Onboarding from '@/components/Onboarding';
import NowSuggestions from '@/components/NowSuggestions';
import DayPlanner from '@/components/DayPlanner';
import Events from '@/components/Events';
import Profile from '@/components/Profile';
import Navigation from '@/components/Navigation';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      fetchUser();
    } else {
      setLoading(false);
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUser(response.data);
    } catch (error) {
      console.error('Failed to fetch user:', error);
      localStorage.removeItem('token');
      setToken(null);
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = (token, userData) => {
    localStorage.setItem('token', token);
    setToken(token);
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50">
        <div className="text-center">
          <div className="loading-spinner"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!token) {
    return <Auth onLogin={handleLogin} />;
  }

  if (!user?.current_stay) {
    return <Onboarding user={user} token={token} onComplete={fetchUser} />;
  }

  return (
    <BrowserRouter>
      <div className="App min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50">
        <Navigation user={user} onLogout={handleLogout} />
        <Routes>
          <Route path="/" element={<NowSuggestions user={user} token={token} />} />
          <Route path="/now" element={<NowSuggestions user={user} token={token} />} />
          <Route path="/planner" element={<DayPlanner user={user} token={token} />} />
          <Route path="/events" element={<Events user={user} token={token} />} />
          <Route path="/profile" element={<Profile user={user} token={token} onUpdate={fetchUser} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;