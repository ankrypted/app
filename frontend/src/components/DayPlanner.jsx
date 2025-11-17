import React, { useState } from 'react';
import axios from 'axios';
import { Calendar, Clock, Sparkles } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const DayPlanner = ({ user, token }) => {
  const [selectedDate, setSelectedDate] = useState('');
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);

  const generatePlan = async () => {
    if (!selectedDate) {
      toast.error('Please select a date');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.get(
        `${API}/suggestion/day?user_id=${user.user_id}&date=${selectedDate}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setPlan(response.data);
      
      if (response.data.error) {
        toast.error('Failed to generate plan');
      } else {
        toast.success('Day plan generated!');
      }
    } catch (error) {
      console.error('Plan generation error:', error);
      toast.error('Failed to generate plan');
    } finally {
      setLoading(false);
    }
  };

  const getTodayDate = () => {
    const today = new Date();
    return today.toISOString().split('T')[0];
  };

  return (
    <div className="max-w-5xl mx-auto p-4 pb-24" data-testid="day-planner-container">
      <div className="mb-8 fade-in">
        <h1 className="text-3xl sm:text-4xl font-bold mb-2 flex items-center gap-3">
          <Calendar className="w-10 h-10 text-blue-600" />
          Day Planner
        </h1>
        <p className="text-lg text-gray-600">
          Get a personalized itinerary for your day in {user.current_stay?.city}
        </p>
      </div>

      {/* Date selector */}
      <div className="glass-card rounded-2xl p-6 mb-6">
        <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Date
            </label>
            <input
              type="date"
              data-testid="date-picker-input"
              min={getTodayDate()}
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <button
            onClick={generatePlan}
            disabled={loading}
            data-testid="generate-plan-button"
            className="btn-primary disabled:opacity-50 mt-6 sm:mt-0 whitespace-nowrap"
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                Generating...
              </span>
            ) : (
              <span className="flex items-center gap-2">
                <Sparkles className="w-5 h-5" />
                Generate Plan
              </span>
            )}
          </button>
        </div>
      </div>

      {/* Plan display */}
      {plan && plan.slots && plan.slots.length > 0 ? (
        <div className="space-y-4" data-testid="day-plan-results">
          <h2 className="text-2xl font-bold mb-4">Your Day Plan</h2>
          {plan.slots.map((slot, index) => (
            <div
              key={index}
              data-testid={`plan-slot-${index}`}
              className="glass-card rounded-2xl p-6 hover-lift"
            >
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-16 h-16 bg-blue-100 rounded-2xl flex items-center justify-center">
                    <Clock className="w-8 h-8 text-blue-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-2xl font-bold text-blue-600">{slot.time}</span>
                    <span className="px-3 py-1 bg-blue-100 text-blue-700 text-sm font-semibold rounded-full">
                      {slot.duration} min
                    </span>
                  </div>
                  <h3 className="text-xl font-bold mb-2" data-testid={`slot-activity-${index}`}>
                    {slot.activity}
                  </h3>
                  {slot.description && (
                    <p className="text-gray-600">{slot.description}</p>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : plan && plan.error ? (
        <div className="glass-card rounded-2xl p-12 text-center">
          <p className="text-red-600 text-lg">{plan.error}</p>
        </div>
      ) : (
        <div className="glass-card rounded-2xl p-12 text-center">
          <Calendar className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-600 text-lg">
            Select a date and generate your personalized day plan
          </p>
        </div>
      )}
    </div>
  );
};

export default DayPlanner;