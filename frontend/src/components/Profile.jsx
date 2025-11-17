import React, { useState } from 'react';
import axios from 'axios';
import { User, MapPin, Calendar, Heart, Settings } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const INTERESTS = [
  'Food', 'Culture', 'Nightlife', 'Nature', 'Shopping',
  'Sports', 'Art', 'History', 'Photography', 'Music'
];

const Profile = ({ user, token, onUpdate }) => {
  const [editing, setEditing] = useState(false);
  const [preferences, setPreferences] = useState(user.preferences || {});
  const [loading, setLoading] = useState(false);

  const toggleInterest = (interest) => {
    const interests = preferences.interests?.includes(interest)
      ? preferences.interests.filter(i => i !== interest)
      : [...(preferences.interests || []), interest];
    setPreferences({ ...preferences, interests });
  };

  const handleSave = async () => {
    setLoading(true);
    try {
      await axios.put(
        `${API}/user/preferences`,
        preferences,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Preferences updated');
      setEditing(false);
      onUpdate();
    } catch (error) {
      console.error('Update error:', error);
      toast.error('Failed to update preferences');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'long',
      year: 'numeric'
    });
  };

  return (
    <div className="max-w-4xl mx-auto p-4 pb-24" data-testid="profile-container">
      <div className="mb-8 fade-in">
        <h1 className="text-3xl sm:text-4xl font-bold mb-2 flex items-center gap-3">
          <User className="w-10 h-10 text-blue-600" />
          My Profile
        </h1>
      </div>

      {/* User info */}
      <div className="glass-card rounded-2xl p-6 mb-6">
        <div className="flex items-center gap-4 mb-6">
          <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-green-500 rounded-full flex items-center justify-center text-white text-3xl font-bold">
            {user.name.charAt(0).toUpperCase()}
          </div>
          <div>
            <h2 className="text-2xl font-bold" data-testid="user-name">{user.name}</h2>
            <p className="text-gray-600" data-testid="user-email">{user.email}</p>
          </div>
        </div>

        {user.current_stay && (
          <div className="space-y-3 text-gray-700">
            <div className="flex items-center gap-2">
              <MapPin className="w-5 h-5 text-blue-600" />
              <span className="font-medium" data-testid="current-stay-location">
                {user.current_stay.area}, {user.current_stay.city}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <Calendar className="w-5 h-5 text-green-600" />
              <span data-testid="stay-dates">
                {formatDate(user.current_stay.check_in)} - {formatDate(user.current_stay.check_out)}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Preferences */}
      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold flex items-center gap-2">
            <Heart className="w-6 h-6 text-red-500" />
            Preferences
          </h2>
          {!editing ? (
            <button
              onClick={() => setEditing(true)}
              data-testid="edit-preferences-button"
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 text-white hover:bg-blue-700 font-medium"
            >
              <Settings className="w-4 h-4" />
              Edit
            </button>
          ) : (
            <div className="flex gap-2">
              <button
                onClick={() => {
                  setEditing(false);
                  setPreferences(user.preferences);
                }}
                data-testid="cancel-edit-button"
                className="px-4 py-2 rounded-xl bg-gray-100 text-gray-700 hover:bg-gray-200 font-medium"
              >
                Cancel
              </button>
              <button
                onClick={handleSave}
                disabled={loading}
                data-testid="save-preferences-button"
                className="px-4 py-2 rounded-xl bg-blue-600 text-white hover:bg-blue-700 font-medium disabled:opacity-50"
              >
                {loading ? 'Saving...' : 'Save'}
              </button>
            </div>
          )}
        </div>

        <div className="space-y-6">
          {/* Interests */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">Interests</label>
            <div className="flex flex-wrap gap-2">
              {INTERESTS.map((interest) => (
                <button
                  key={interest}
                  data-testid={`interest-tag-${interest.toLowerCase()}`}
                  onClick={() => editing && toggleInterest(interest)}
                  disabled={!editing}
                  className={`px-4 py-2 rounded-full font-medium ${
                    preferences.interests?.includes(interest)
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-100 text-gray-700'
                  } ${editing ? 'cursor-pointer hover:opacity-80' : 'cursor-default'}`}
                >
                  {interest}
                </button>
              ))}
            </div>
          </div>

          {/* Budget */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">Budget</label>
            <div className="flex gap-4">
              {['low', 'medium', 'high'].map((b) => (
                <button
                  key={b}
                  data-testid={`budget-${b}`}
                  onClick={() => editing && setPreferences({ ...preferences, budget: b })}
                  disabled={!editing}
                  className={`flex-1 py-3 rounded-xl font-medium ${
                    preferences.budget === b
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-100 text-gray-700'
                  } ${editing ? 'cursor-pointer hover:opacity-80' : 'cursor-default'}`}
                >
                  {b.charAt(0).toUpperCase() + b.slice(1)}
                </button>
              ))}
            </div>
          </div>

          {/* Pace */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">Travel Pace</label>
            <div className="flex gap-4">
              {['relaxed', 'moderate', 'fast'].map((p) => (
                <button
                  key={p}
                  data-testid={`pace-${p}`}
                  onClick={() => editing && setPreferences({ ...preferences, pace: p })}
                  disabled={!editing}
                  className={`flex-1 py-3 rounded-xl font-medium ${
                    preferences.pace === p
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-100 text-gray-700'
                  } ${editing ? 'cursor-pointer hover:opacity-80' : 'cursor-default'}`}
                >
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;