"use client"

import { useState, useEffect, useRef } from "react"
import { useRouter, useParams } from "next/navigation"
import PersonalizedInstructions from "@/components/personalized-instructions"

export default function ExercisePage() {
  const router = useRouter()
  const params = useParams()
  const exerciseId = params.id as string

  const videoRef = useRef<HTMLVideoElement | null>(null)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)

  const [stream, setStream] = useState<MediaStream | null>(null)
  const [profile, setProfile] = useState<any>(null)
  const [instructions, setInstructions] = useState<string>("")
  const [loading, setLoading] = useState(false)
  const [demoStarted, setDemoStarted] = useState(false)
  const [status, setStatus] = useState<string>("")

  const exerciseInfo: Record<
    string,
    { name: string; description: string; color: string }
  > = {
    squat: {
      name: "Squat",
      description: "Build leg strength with proper form",
      color: "bg-emerald-600",
    },
    yoga: {
      name: "Yoga",
      description: "Improve flexibility and balance",
      color: "bg-blue-600",
    },
    jumpjacks: {
      name: "Jump Jacks",
      description: "Boost cardio and coordination",
      color: "bg-orange-600",
    },
  }

  // camera
  useEffect(() => {
    const startCamera = async () => {
      try {
        const mediaStream = await navigator.mediaDevices.getUserMedia({
          video: { width: 1280, height: 720 },
          audio: false,
        })
        setStream(mediaStream)
        if (videoRef.current) {
          videoRef.current.srcObject = mediaStream
        }
      } catch (err) {
        console.error("Error accessing camera:", err)
        setStatus("Could not access camera. Check browser permissions.")
      }
    }

    startCamera()

    return () => {
      if (stream) {
        stream.getTracks().forEach((t) => t.stop())
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // choose backend endpoint per exercise
  const getAnalyzeEndpoint = () => {
    if (exerciseId === "squat") {
      return "http://127.0.0.1:5000/api/analyze/squat_frame"
    }
    if (exerciseId === "yoga") {
      return "http://127.0.0.1:5000/api/analyze/yoga_simple"
    }
    if (exerciseId === "jumpjacks") {
      return "http://127.0.0.1:5000/api/analyze/jumpjacks_simple"
    }
    return ""
  }

  const captureAndSendFrame = async () => {
    if (!videoRef.current || !canvasRef.current) return
    const video = videoRef.current
    const canvas = canvasRef.current
    const ctx = canvas.getContext("2d")
    if (!ctx || video.videoWidth === 0 || video.videoHeight === 0) return

    const endpoint = getAnalyzeEndpoint()
    if (!endpoint) return

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height)

    canvas.toBlob(
      async (blob) => {
        if (!blob) return
        try {
          const formData = new FormData()
          formData.append("frame", blob, "frame.jpg")

          const res = await fetch(endpoint, {
            method: "POST",
            body: formData,
          })
          const data = await res.json()
          if (data.success) {
            // all three sessions return feedback + rep_count (or pose index etc. for yoga)
            const repText =
              typeof data.rep_count === "number"
                ? ` | Reps: ${data.rep_count}`
                : ""
            setStatus(`${data.feedback || ""}${repText}`)
          } else {
            setStatus("Backend returned error")
          }
        } catch (err) {
          console.error("Error sending frame:", err)
          setStatus("Error sending frame to backend")
        }
      },
      "image/jpeg",
      0.7,
    )
  }

  // send frames periodically when demo started
  useEffect(() => {
    if (!demoStarted) return

    const interval = setInterval(() => {
      captureAndSendFrame()
    }, 500)

    return () => {
      clearInterval(interval)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [demoStarted, exerciseId])

  // load profile (unchanged)
  useEffect(() => {
    const savedProfile = localStorage.getItem("userProfile")
    if (savedProfile) {
      const profileData = JSON.parse(savedProfile)
      setProfile(profileData)
    }
  }, [exerciseId])

  const startExercise = () => {
    if (demoStarted) return
    setDemoStarted(true)
    setStatus("Streaming frames to backend...")
  }

  const exercise = exerciseInfo[exerciseId]
  if (!exercise) {
    return (
      <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
        <div className="container mx-auto px-4 py-16 text-center">
          <p className="text-white text-2xl">Exercise not found</p>
          <button
            onClick={() => router.back()}
            className="mt-6 px-6 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
          >
            Go Back
          </button>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-6">
          <button
            onClick={() => router.back()}
            className="text-slate-400 hover:text-white mb-4 inline-block"
          >
            ← Back
          </button>
          <div
            className={`${exercise.color} rounded-lg inline-block px-4 py-2 mb-4`}
          >
            <h1 className="text-3xl font-bold text-white">{exercise.name}</h1>
          </div>
          <p className="text-slate-300 mt-2">{exercise.description}</p>
        </div>
      </header>

      <div className="container mx-auto px-4 py-12">
        <div className="grid gap-8 lg:grid-cols-3">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-8">
            {/* Webcam */}
            <div className="rounded-xl overflow-hidden border border-slate-700 bg-black">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="w-full h-auto"
              />
            </div>

            {/* Hidden canvas */}
            <canvas ref={canvasRef} style={{ display: "none" }} />

            {/* Instructions (you can re‑enable your generateInstructions later) */}
            {loading ? (
              <div className="text-center py-12">
                <div className="inline-block">
                  <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500" />
                </div>
                <p className="text-white mt-4">
                  Generating personalized instructions...
                </p>
              </div>
            ) : instructions ? (
              <PersonalizedInstructions
                exercise={exerciseId}
                instructions={instructions}
              />
            ) : null}

            {/* Status */}
            {demoStarted && (
              <div className="bg-blue-500/20 border border-blue-500/50 rounded-xl p-6">
                <p className="text-blue-200 text-center">
                  {status ||
                    "Frames are being analyzed. Move to see feedback here."}
                </p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {profile && (
              <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-6 border border-slate-700">
                <h3 className="text-white font-semibold mb-4">Your Profile</h3>
                <div className="space-y-3">
                  <div>
                    <p className="text-slate-400 text-sm">Name</p>
                    <p className="text-white font-medium">{profile.name}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Fitness Level</p>
                    <p className="text-white font-medium capitalize">
                      {profile.skillLevel}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm">Frequency</p>
                    <p className="text-white font-medium capitalize">
                      {profile.frequency}
                    </p>
                  </div>
                </div>
              </div>
            )}

            <button
              onClick={startExercise}
              disabled={loading || demoStarted}
              className={`w-full px-6 py-4 rounded-lg font-semibold transition-all ${
                demoStarted
                  ? "bg-slate-600 text-slate-300 cursor-not-allowed"
                  : `${exercise.color} text-white hover:opacity-90`
              }`}
            >
              {demoStarted ? "Demo Running..." : "Start AI-Powered Demo"}
            </button>
          </div>
        </div>
      </div>
    </main>
  )
}
