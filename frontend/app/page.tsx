"use client"
import Link from "next/link"
import ExerciseCard from "@/components/exercise-card"

export default function Home() {
  const exercises = [
    {
      id: "squat",
      name: "Squat",
      description: "Build leg strength with proper form",
      color: "bg-emerald-600 hover:bg-emerald-700",
    },
    {
      id: "yoga",
      name: "Yoga",
      description: "Improve flexibility and balance",
      color: "bg-blue-600 hover:bg-blue-700",
    },
    {
      id: "jumpjacks",
      name: "Jump Jacks",
      description: "Boost cardio and coordination",
      color: "bg-orange-600 hover:bg-orange-700",
    },
  ]

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-white">FitCoach</h1>
        </div>
      </header>

      <div className="container mx-auto px-4 py-16">
        {/* Hero Section */}
        <div className="mb-16 max-w-3xl">
          <h2 className="mb-4 text-5xl font-bold text-white text-pretty">Your Personal AI-Powered Fitness Coach</h2>
          <p className="text-xl text-slate-300 leading-relaxed">
            Train smarter with real-time form correction and personalized guidance. Select an exercise below to get
            started.
          </p>
        </div>

        {/* Exercise Cards */}
        <div className="mb-20 grid gap-6 md:grid-cols-3">
          {exercises.map((exercise) => (
            <ExerciseCard key={exercise.id} exercise={exercise} />
          ))}
        </div>

        {/* Call-to-Action Section */}
        <div className="bg-gradient-to-r from-emerald-900/30 to-blue-900/30 border border-emerald-800/50 rounded-2xl p-12">
          <div className="flex flex-col items-center gap-8 text-center md:flex-row md:text-left md:justify-between md:items-start">
            <div className="flex-1">
              <p className="text-2xl font-semibold text-white mb-2">Try Our Free Computer Coach</p>
              <p className="text-slate-300 text-lg">
                Get real-life form correction and personalized workout plans tailored to your fitness level and goals.
              </p>
            </div>
            <Link
              href="/profile-setup"
              className="px-8 py-4 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg transition-colors whitespace-nowrap"
            >
              Start Your Profile
            </Link>
          </div>
        </div>

        {/* Benefits Section */}
        <div className="mt-20 grid gap-8 md:grid-cols-3 text-center">
          <div className="p-6">
            <div className="mb-4 text-4xl">📊</div>
            <h3 className="text-xl font-semibold text-white mb-2">Personalized Plans</h3>
            <p className="text-slate-400">Custom workout programs based on your level and goals</p>
          </div>
          <div className="p-6">
            <div className="mb-4 text-4xl">🎯</div>
            <h3 className="text-xl font-semibold text-white mb-2">Real-Time Correction</h3>
            <p className="text-slate-400">AI-powered form analysis to prevent injuries</p>
          </div>
          <div className="p-6">
            <div className="mb-4 text-4xl">📈</div>
            <h3 className="text-xl font-semibold text-white mb-2">Progress Tracking</h3>
            <p className="text-slate-400">Monitor your improvement over time</p>
          </div>
        </div>
      </div>
    </main>
  )
}
