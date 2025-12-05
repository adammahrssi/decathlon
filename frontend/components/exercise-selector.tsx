"use client"

interface Exercise {
  id: string
  name: string
  description: string
  icon: string
  color: string
}

interface ExerciseSelectorProps {
  exercises: Exercise[]
  onSelectExercise: (id: string) => void
}

export default function ExerciseSelector({ exercises, onSelectExercise }: ExerciseSelectorProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {exercises.map((exercise) => (
        <button
          key={exercise.id}
          onClick={() => onSelectExercise(exercise.id)}
          className="group relative overflow-hidden rounded-xl p-8 transition-all hover:scale-105 active:scale-95"
        >
          <div className={`absolute inset-0 bg-gradient-to-br ${exercise.color} opacity-90`} />
          <div className="absolute inset-0 bg-black/20 group-hover:bg-black/10 transition-all" />

          <div className="relative z-10 space-y-4">
            <div className="text-6xl">{exercise.icon}</div>
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">{exercise.name}</h2>
              <p className="text-white/90 text-sm">{exercise.description}</p>
            </div>
            <div className="pt-4">
              <span className="inline-block px-4 py-2 bg-white/20 hover:bg-white/30 text-white text-sm font-medium rounded-lg transition-colors">
                Start Exercise →
              </span>
            </div>
          </div>
        </button>
      ))}
    </div>
  )
}
