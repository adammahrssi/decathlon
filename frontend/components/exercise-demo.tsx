"use client"

import { useEffect, useRef } from "react"

interface ExerciseDemoProps {
  exercise: string
  onStatus: (status: string) => void
}

export default function ExerciseDemo({ exercise, onStatus }: ExerciseDemoProps) {
  const iframeRef = useRef<HTMLIFrameElement>(null)

  useEffect(() => {
    onStatus("Demo window opened - Follow the on-screen instructions")
  }, [onStatus])

  return (
    <div className="bg-slate-800/50 rounded-xl p-8 border border-slate-700">
      <h3 className="text-white font-semibold mb-4">Live Demo</h3>
      <p className="text-slate-300 mb-4">
        A new window with your exercise demo should have appeared. Check your screen and follow the instructions.
      </p>
      <p className="text-slate-400 text-sm">Press ESC in the demo window to close it and return here.</p>
    </div>
  )
}
