"use client"

import type React from "react"

import { useState } from "react"

interface QuestionnaireFormProps {
  onComplete: (profileData: any) => void
}

export default function QuestionnaireForm({ onComplete }: QuestionnaireFormProps) {
  const [formData, setFormData] = useState({
    name: "",
    skillLevel: "beginner",
    sports: [] as string[],
    frequency: "moderate",
    goals: [] as string[],
    workoutType: "mixed",
  })

  const sportsOptions = ["Running", "Cycling", "Swimming", "Weightlifting", "Yoga", "Sports"]
  const goalsOptions = ["Build Strength", "Improve Flexibility", "Lose Weight", "Increase Endurance", "Better Balance"]
  const frequencyOptions = ["Rarely", "Occasional", "Moderate", "Frequent", "Daily"]

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onComplete(formData)
  }

  const handleCheckboxChange = (field: "sports" | "goals", value: string) => {
    setFormData((prev) => ({
      ...prev,
      [field]: prev[field].includes(value) ? prev[field].filter((item) => item !== value) : [...prev[field], value],
    }))
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-2xl mx-auto">
      <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-8 border border-slate-700">
        {/* Name */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">What's your name?</label>
          <input
            type="text"
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            className="w-full px-4 py-3 bg-slate-700 text-white rounded-lg border border-slate-600 focus:border-emerald-500 focus:outline-none"
            placeholder="Enter your name"
            required
          />
        </div>

        {/* Skill Level */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">What's your fitness level?</label>
          <div className="flex gap-4">
            {["beginner", "intermediate", "advanced"].map((level) => (
              <label key={level} className="flex items-center cursor-pointer">
                <input
                  type="radio"
                  name="skillLevel"
                  value={level}
                  checked={formData.skillLevel === level}
                  onChange={(e) => setFormData({ ...formData, skillLevel: e.target.value })}
                  className="w-4 h-4"
                />
                <span className="ml-2 text-slate-300 capitalize">{level}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Sports */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">Which sports/activities do you practice?</label>
          <div className="grid gap-3">
            {sportsOptions.map((sport) => (
              <label key={sport} className="flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={formData.sports.includes(sport)}
                  onChange={() => handleCheckboxChange("sports", sport)}
                  className="w-4 h-4"
                />
                <span className="ml-2 text-slate-300">{sport}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Frequency */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">How often do you train?</label>
          <select
            value={formData.frequency}
            onChange={(e) => setFormData({ ...formData, frequency: e.target.value })}
            className="w-full px-4 py-3 bg-slate-700 text-white rounded-lg border border-slate-600 focus:border-emerald-500 focus:outline-none"
          >
            {frequencyOptions.map((freq) => (
              <option key={freq} value={freq.toLowerCase()}>
                {freq}
              </option>
            ))}
          </select>
        </div>

        {/* Goals */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">What are your fitness goals?</label>
          <div className="grid gap-3">
            {goalsOptions.map((goal) => (
              <label key={goal} className="flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={formData.goals.includes(goal)}
                  onChange={() => handleCheckboxChange("goals", goal)}
                  className="w-4 h-4"
                />
                <span className="ml-2 text-slate-300">{goal}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Workout Type */}
        <div className="mb-8">
          <label className="block text-white font-semibold mb-3">Preferred workout type?</label>
          <div className="flex gap-4 flex-wrap">
            {["cardio", "strength", "flexibility", "mixed"].map((type) => (
              <label key={type} className="flex items-center cursor-pointer">
                <input
                  type="radio"
                  name="workoutType"
                  value={type}
                  checked={formData.workoutType === type}
                  onChange={(e) => setFormData({ ...formData, workoutType: e.target.value })}
                  className="w-4 h-4"
                />
                <span className="ml-2 text-slate-300 capitalize">{type}</span>
              </label>
            ))}
          </div>
        </div>

        <button
          type="submit"
          className="w-full px-6 py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg transition-colors"
        >
          Continue to Summary
        </button>
      </div>
    </form>
  )
}
