"use client"

import { useState, useEffect } from "react"
import Link from "next/link"
import PersonalizedInstructions from "@/components/personalized-instructions"

interface GeneratedExercise {
  id: string
  name: string
  description: string
  reason: string
  color: string
}

export default function PersonalizedPlan() {
  const [profile, setProfile] = useState<any>(null)
  const [exercises, setExercises] = useState<GeneratedExercise[]>([])
  const [instructions, setInstructions] = useState<string>("")
  const [loading, setLoading] = useState(false)
  const [loadingExercises, setLoadingExercises] = useState(false)
  const [selectedExercise, setSelectedExercise] = useState<string>("")
  const [selectedExerciseName, setSelectedExerciseName] = useState<string>("")
  const [error, setError] = useState<string>("")

  useEffect(() => {
    const savedProfile = localStorage.getItem("userProfile")
    if (savedProfile) {
      const profileData = JSON.parse(savedProfile)
      setProfile(profileData)
      generateExercises(profileData)
    }
  }, [])

  const generateExercises = async (userProfile: any) => {
    setLoadingExercises(true)
    setError("")
    try {
      const response = await fetch("/api/generate-exercises", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          profile: userProfile,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      if (data.error) {
        setError(data.error)
        setExercises([])
      } else if (data.exercises && Array.isArray(data.exercises)) {
        setExercises(data.exercises)
        setError("")
      } else {
        setError("Invalid response format from server")
        setExercises([])
      }
    } catch (error: any) {
      console.error("Error generating exercises:", error)
      setError(error.message || "Failed to generate exercises. Please check your API configuration and try again.")
      setExercises([])
    } finally {
      setLoadingExercises(false)
    }
  }

  const generateInstructions = async (exercise: GeneratedExercise) => {
    setSelectedExercise(exercise.id)
    setSelectedExerciseName(exercise.name)
    setLoading(true)
    setInstructions("")
    setError("")
    try {
      const response = await fetch("/api/generate-instructions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          exercise: exercise.name,
          exerciseDescription: exercise.description,
          userLevel: profile?.skillLevel || "beginner",
          goals: profile?.goals || [],
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      if (data.error) {
        setError(data.error)
        setInstructions("")
      } else {
        setInstructions(data.instructions || "Failed to generate instructions")
        setError("")
      }
    } catch (error: any) {
      console.error("Error:", error)
      setError(error.message || "Error generating instructions. Please try again.")
      setInstructions("")
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-6 flex items-center justify-between">
          <div>
            <Link href="/" className="text-slate-400 hover:text-white mb-2 inline-block">
              ← Back to Home
            </Link>
            <h1 className="text-3xl font-bold text-white">Your Personalized Plan</h1>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-16">
        {profile && (
          <div className="mb-12">
            <p className="text-slate-300 text-lg mb-2">
              Welcome back, <span className="font-semibold text-white">{profile.name}</span>!
            </p>
            <p className="text-slate-400">
              Based on your {profile.skillLevel} fitness level and {profile.frequency} training frequency, here are
              customized exercises for you.
            </p>
          </div>
        )}

        {/* Exercise Selection Grid */}
        {loadingExercises ? (
          <div className="text-center py-12 mb-12">
            <div className="inline-block">
              <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
            </div>
            <p className="text-white mt-4">Generating your personalized exercises based on your profile...</p>
          </div>
        ) : exercises.length > 0 ? (
          <div className="grid gap-6 md:grid-cols-3 mb-12">
            {exercises.map((exercise) => (
              <button
                key={exercise.id}
                onClick={() => generateInstructions(exercise)}
                className={`${exercise.color} rounded-xl p-8 text-left transition-all duration-300 transform hover:scale-105 ${
                  selectedExercise === exercise.id ? "ring-2 ring-white" : ""
                }`}
              >
                <h3 className="text-2xl font-bold text-white mb-2">{exercise.name}</h3>
                <p className="text-white/90 mb-3">{exercise.description}</p>
                <p className="text-white/70 text-sm italic mb-2">💡 {exercise.reason}</p>
                <p className="text-white/90 text-sm font-semibold mt-4">
                  {selectedExercise === exercise.id
                    ? "Loading instructions..."
                    : "Click for detailed instructions →"}
                </p>
              </button>
            ))}
          </div>
        ) : (
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 mb-12 text-center">
            {error ? (
              <div className="space-y-4">
                <p className="text-red-400 font-semibold text-lg mb-2">Error: {error}</p>
                <p className="text-slate-300 text-sm mb-4">
                  {error.includes("API key") || error.includes("LLM")
                    ? "Please configure your GITHUB_TOKEN environment variable."
                    : "Please try again or check your profile setup."}
                </p>
                <button
                  onClick={() => profile && generateExercises(profile)}
                  className="px-6 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg transition-colors"
                >
                  Retry
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                <p className="text-slate-300">No exercises generated. Please try again or check your profile setup.</p>
                {profile && (
                  <button
                    onClick={() => generateExercises(profile)}
                    className="px-6 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg transition-colors"
                  >
                    Generate Exercises
                  </button>
                )}
              </div>
            )}
          </div>
        )}

        {/* Instructions Display */}
        {instructions && !loading && selectedExerciseName && (
          <PersonalizedInstructions exercise={selectedExerciseName} instructions={instructions} />
        )}

        {loading && (
          <div className="text-center py-12">
            <div className="inline-block">
              <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
            </div>
            <p className="text-white mt-4">Generating your personalized instructions...</p>
          </div>
        )}

        {error && !loading && !loadingExercises && (
          <div className="bg-red-500/20 border border-red-500/50 rounded-xl p-6 mb-12">
            <p className="text-red-300 font-semibold mb-2">Error</p>
            <p className="text-red-200 text-sm">{error}</p>
          </div>
        )}
      </div>
    </main>
  )
}
