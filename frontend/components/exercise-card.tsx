"use client"

import Link from "next/link"

interface ExerciseCardProps {
  exercise: {
    id: string
    name: string
    description: string
    color: string
  }
}

export default function ExerciseCard({ exercise }: ExerciseCardProps) {
  const iconMap: Record<string, string> = {
    squat: "🦵",
    yoga: "🧘",
    jumpjacks: "🤸",
  }

  return (
    <Link href={`/exercise/${exercise.id}`}>
      <div
        className={`${exercise.color} rounded-xl p-8 cursor-pointer transition-all duration-300 transform hover:scale-105 hover:shadow-2xl`}
      >
        <div className="text-6xl mb-4">{iconMap[exercise.id]}</div>
        <h3 className="text-2xl font-bold text-white mb-2">{exercise.name}</h3>
        <p className="text-white/90 mb-4">{exercise.description}</p>
        <div className="flex items-center text-white font-semibold">
          Start Training
          <span className="ml-2">→</span>
        </div>
      </div>
    </Link>
  )
}
