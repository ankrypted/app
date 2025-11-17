import React, { useState } from 'react';
import axios from 'axios';
import { Calendar, MapPin, Heart } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const CITIES = [
  { name: 'Bangalore', lat: 12.9716, lon: 77.5946 },
  { name: 'Delhi', lat: 28.6139, lon: 77.2090 },
  { name: 'Mumbai', lat: 19.0760, lon: 72.8777 },
  { name: 'Jaipur', lat: 26.9124, lon: 75.7873 }
];

const AREAS = {
  'Bangalore': ['Indiranagar', 'Koramangala', 'MG Road', 'Whitefield', 'Malleshwaram'],
  'Delhi': ['Connaught Place', 'Hauz Khas', 'Chandni Chowk', 'Lodhi Colony', 'INA'],
  'Mumbai': ['Bandra', 'Colaba', 'Juhu', 'Fort', 'Andheri'],
  'Jaipur': ['Pink City', 'C-Scheme', 'MI Road', 'Diggi Palace']
};

const INTERESTS = [
  'Food', 'Culture', 'Nightlife', 'Nature', 'Shopping', 
  'Sports', 'Art', 'History', 'Photography', 'Music'
];

const Onboarding = ({ user, token, onComplete }) => {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    city: '',
    area: '',
    checkIn: '',
    checkOut: '',
    interests: [],
    budget: 'medium',
    pace: 'moderate'
  });
  const [loading, setLoading] = useState(false);

  const handleCitySelect = (city) => {
    setFormData({ ...formData, city: city.name, area: '' });
    setStep(2);
  };

  const handleAreaSelect = (area) => {
    setFormData({ ...formData, area });
    setStep(3);
  };

  const toggleInterest = (interest) => {
    const interests = formData.interests.includes(interest)
      ? formData.interests.filter(i => i !== interest)
      : [...formData.interests, interest];
    setFormData({ ...formData, interests });
  };

  const handleSubmit = async () => {
    if (!formData.checkIn || !formData.checkOut) {
      toast.error('Please select check-in and check-out dates');
      return;
    }

    setLoading(true);
    try {
      const cityData = CITIES.find(c => c.name === formData.city);
      
      // Create stay
      await axios.post(`${API}/user/stay`, {
        city: formData.city,
        area: formData.area,
        check_in: formData.checkIn,
        check_out: formData.checkOut,
        latitude: cityData.lat,
        longitude: cityData.lon
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      // Update preferences
      await axios.put(`${API}/user/preferences`, {
        interests: formData.interests,
        budget: formData.budget,
        pace: formData.pace,
        dietary: []
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      toast.success('Setup complete! Let\'s explore.');
      onComplete();
    } catch (error) {
      console.error('Onboarding error:', error);
      toast.error('Failed to complete setup');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-white to-green-50 p-4">
      <div className="w-full max-w-3xl">
        <div className="glass-card rounded-3xl p-8 fade-in" data-testid="onboarding-container">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold gradient-text mb-2">Let's Plan Your Stay</h1>
            <p className="text-gray-600">Tell us about your trip to get personalized recommendations</p>
          </div>

          {/* Progress indicator */}
          <div className="flex justify-center mb-8">
            {[1, 2, 3, 4].map((s) => (
              <div key={s} className="flex items-center">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold ${
                  step >= s ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-500'
                }`}>
                  {s}
                </div>
                {s < 4 && <div className={`w-12 h-1 ${
                  step > s ? 'bg-blue-600' : 'bg-gray-200'
                }`}></div>}
              </div>
            ))}
          </div>

          {/* Step 1: City */}
          {step === 1 && (
            <div className="space-y-4" data-testid="onboarding-step-city">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                <MapPin className="w-5 h-5 text-blue-600" />
                Which city are you visiting?
              </h2>
              <div className="grid grid-cols-2 gap-4">
                {CITIES.map((city) => (
                  <button
                    key={city.name}
                    data-testid={`city-option-${city.name.toLowerCase()}`}
                    onClick={() => handleCitySelect(city)}
                    className="p-6 rounded-xl border-2 border-gray-200 hover:border-blue-600 hover:bg-blue-50 text-left font-semibold text-lg card-hover"
                  >
                    {city.name}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 2: Area */}
          {step === 2 && (
            <div className="space-y-4" data-testid="onboarding-step-area">
              <h2 className="text-xl font-semibold">Where in {formData.city} are you staying?</h2>
              <div className="grid grid-cols-2 gap-4">
                {AREAS[formData.city]?.map((area) => (
                  <button
                    key={area}
                    data-testid={`area-option-${area.toLowerCase().replace(/ /g, '-')}`}
                    onClick={() => handleAreaSelect(area)}
                    className="p-4 rounded-xl border-2 border-gray-200 hover:border-blue-600 hover:bg-blue-50 text-left font-medium card-hover"
                  >
                    {area}
                  </button>
                ))}
              </div>
              <button onClick={() => setStep(1)} className="text-blue-600 hover:underline">
                ← Back to cities
              </button>
            </div>
          )}

          {/* Step 3: Dates */}
          {step === 3 && (
            <div className="space-y-6" data-testid="onboarding-step-dates">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                <Calendar className="w-5 h-5 text-blue-600" />
                When are you staying?
              </h2>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Check-in</label>
                  <input
                    type="date"
                    data-testid="checkin-date-input"
                    className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={formData.checkIn}
                    onChange={(e) => setFormData({ ...formData, checkIn: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Check-out</label>
                  <input
                    type="date"
                    data-testid="checkout-date-input"
                    className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={formData.checkOut}
                    onChange={(e) => setFormData({ ...formData, checkOut: e.target.value })}
                  />
                </div>
              </div>
              <div className="flex gap-4">
                <button onClick={() => setStep(2)} className="btn-secondary flex-1">
                  ← Back
                </button>
                <button onClick={() => setStep(4)} className="btn-primary flex-1">
                  Next →
                </button>
              </div>
            </div>
          )}

          {/* Step 4: Preferences */}
          {step === 4 && (
            <div className="space-y-6" data-testid="onboarding-step-preferences">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                <Heart className="w-5 h-5 text-red-500" />
                What are you interested in?
              </h2>
              <div className="flex flex-wrap gap-2">
                {INTERESTS.map((interest) => (
                  <button
                    key={interest}
                    data-testid={`interest-${interest.toLowerCase()}`}
                    onClick={() => toggleInterest(interest)}
                    className={`px-6 py-3 rounded-full font-medium ${
                      formData.interests.includes(interest)
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {interest}
                  </button>
                ))}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Budget</label>
                <div className="flex gap-4">
                  {['low', 'medium', 'high'].map((b) => (
                    <button
                      key={b}
                      data-testid={`budget-${b}`}
                      onClick={() => setFormData({ ...formData, budget: b })}
                      className={`flex-1 py-3 rounded-xl font-medium ${
                        formData.budget === b
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {b.charAt(0).toUpperCase() + b.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Travel Pace</label>
                <div className="flex gap-4">
                  {['relaxed', 'moderate', 'fast'].map((p) => (
                    <button
                      key={p}
                      data-testid={`pace-${p}`}
                      onClick={() => setFormData({ ...formData, pace: p })}
                      className={`flex-1 py-3 rounded-xl font-medium ${
                        formData.pace === p
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {p.charAt(0).toUpperCase() + p.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex gap-4">
                <button onClick={() => setStep(3)} className="btn-secondary flex-1">
                  ← Back
                </button>
                <button
                  onClick={handleSubmit}
                  disabled={loading}
                  data-testid="onboarding-complete-button"
                  className="btn-primary flex-1 disabled:opacity-50"
                >
                  {loading ? 'Setting up...' : 'Complete Setup'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Onboarding;