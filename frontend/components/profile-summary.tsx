"use client"

interface ProfileSummaryProps {
  profile: any
  onContinue: () => void
}

export default function ProfileSummary({ profile, onContinue }: ProfileSummaryProps) {
  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-gradient-to-r from-emerald-900/20 to-blue-900/20 border border-emerald-800/50 rounded-xl p-8">
        <h2 className="text-3xl font-bold text-white mb-8 text-center">Your Profile Summary</h2>

        <div className="space-y-6 mb-8">
          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Name</p>
            <p className="text-white text-lg font-semibold">{profile.name}</p>
          </div>

          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Fitness Level</p>
            <p className="text-white text-lg font-semibold capitalize">{profile.skillLevel}</p>
          </div>

          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Sports/Activities</p>
            <div className="flex flex-wrap gap-2 mt-2">
              {profile.sports.map((sport: string) => (
                <span key={sport} className="bg-emerald-600 text-white px-3 py-1 rounded-full text-sm">
                  {sport}
                </span>
              ))}
            </div>
          </div>

          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Training Frequency</p>
            <p className="text-white text-lg font-semibold capitalize">{profile.frequency}</p>
          </div>

          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Goals</p>
            <div className="flex flex-wrap gap-2 mt-2">
              {profile.goals.map((goal: string) => (
                <span key={goal} className="bg-blue-600 text-white px-3 py-1 rounded-full text-sm">
                  {goal}
                </span>
              ))}
            </div>
          </div>

          <div className="bg-slate-800/50 rounded-lg p-4">
            <p className="text-slate-400 text-sm">Workout Type Preference</p>
            <p className="text-white text-lg font-semibold capitalize">{profile.workoutType}</p>
          </div>
        </div>

        <button
          onClick={onContinue}
          className="w-full px-6 py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg transition-colors"
        >
          Get Personalized Plan
        </button>
      </div>
    </div>
  )
}
