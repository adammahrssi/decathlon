"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import QuestionnaireForm from "@/components/questionnaire-form"
import ProfileSummary from "@/components/profile-summary"

export default function ProfileSetup() {
  const router = useRouter()
  const [profile, setProfile] = useState<any>(null)
  const [step, setStep] = useState<"questionnaire" | "summary">("questionnaire")

  const handleQuestionnaireComplete = (profileData: any) => {
    setProfile(profileData)
    setStep("summary")
  }

  const handleContinue = () => {
    // Save profile to localStorage or backend
    localStorage.setItem("userProfile", JSON.stringify(profile))
    router.push("/personalized-plan")
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-6">
          <button onClick={() => router.back()} className="text-slate-400 hover:text-white mb-4">
            ← Back
          </button>
          <h1 className="text-3xl font-bold text-white">Build Your Profile</h1>
        </div>
      </header>

      <div className="container mx-auto px-4 py-16">
        {step === "questionnaire" ? (
          <QuestionnaireForm onComplete={handleQuestionnaireComplete} />
        ) : (
          <ProfileSummary profile={profile} onContinue={handleContinue} />
        )}
      </div>
    </main>
  )
}
