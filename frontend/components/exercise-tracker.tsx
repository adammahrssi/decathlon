"use client"

import { useState, useEffect } from "react"

interface ExerciseTrackerProps {
  exercise: string
}

export default function ExerciseTracker({ exercise }: ExerciseTrackerProps) {
  const [isActive, setIsActive] = useState(false)
  const [stats, setStats] = useState({ reps: 0, duration: 0 })
  const [feedback, setFeedback] = useState("Ready to start!")

  const exerciseNames: Record<string, string> = {
    squat: "Squat",
    yoga: "Yoga",
    jumpjacks: "Jump Jacks",
  }

  useEffect(() => {
    if (!isActive) return

    const interval = setInterval(() => {
      setStats((prev) => ({
        ...prev,
        duration: prev.duration + 1,
      }))
    }, 1000)

    return () => clearInterval(interval)
  }, [isActive])

  const handleStart = () => {
    setIsActive(true)
    setFeedback("Starting your " + exerciseNames[exercise] + "...")

    // Simulate calling the Python script
    fetch("/api/start-exercise", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ exercise }),
    }).catch(console.error)
  }

  const handleStop = () => {
    setIsActive(false)
    setFeedback("Exercise completed! Great work!")
  }

  const handleReset = () => {
    setIsActive(false)
    setStats({ reps: 0, duration: 0 })
    setFeedback("Ready to start!")
  }

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, "0")}`
  }

  return (
    <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 backdrop-blur-sm">
      <h3 className="text-2xl font-bold text-white mb-6">{exerciseNames[exercise]} Tracker</h3>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-slate-900/50 rounded-lg p-4 text-center">
          <p className="text-slate-400 text-sm mb-2">Reps</p>
          <p className="text-3xl font-bold text-blue-400">{stats.reps}</p>
        </div>
        <div className="bg-slate-900/50 rounded-lg p-4 text-center">
          <p className="text-slate-400 text-sm mb-2">Duration</p>
          <p className="text-3xl font-bold text-green-400">{formatTime(stats.duration)}</p>
        </div>
        <div className="bg-slate-900/50 rounded-lg p-4 text-center md:col-span-2">
          <p className="text-slate-400 text-sm mb-2">Status</p>
          <p className="text-lg font-semibold text-purple-400">{isActive ? "🔴 Live" : "⚪ Ready"}</p>
        </div>
      </div>

      <div className="bg-slate-900/50 rounded-lg p-6 mb-8 min-h-24 flex items-center justify-center">
        <p className="text-center text-slate-200">{feedback}</p>
      </div>

      <div className="flex gap-4 justify-center">
        {!isActive ? (
          <button
            onClick={handleStart}
            className="px-8 py-3 bg-green-500 hover:bg-green-600 text-white font-semibold rounded-lg transition-colors"
          >
            Start Exercise
          </button>
        ) : (
          <button
            onClick={handleStop}
            className="px-8 py-3 bg-red-500 hover:bg-red-600 text-white font-semibold rounded-lg transition-colors"
          >
            Stop Exercise
          </button>
        )}
        <button
          onClick={handleReset}
          className="px-8 py-3 bg-slate-600 hover:bg-slate-500 text-white font-semibold rounded-lg transition-colors"
        >
          Reset
        </button>
      </div>
    </div>
  )
}
