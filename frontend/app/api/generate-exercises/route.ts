import { type NextRequest, NextResponse } from "next/server"

export async function POST(request: NextRequest) {
  try {
    const { profile } = await request.json()

    if (!profile) {
      return NextResponse.json({ error: "Profile data is required" }, { status: 400 })
    }

    // Use environment variables for LLM configuration
    const endpoint = process.env.GITHUB_MODELS_ENDPOINT || "https://models.github.ai/inference"
    const model = process.env.LLM_MODEL || "meta/Llama-4-Scout-17B-16E-Instruct"
    const token = process.env.GITHUB_TOKEN

    if (!token) {
      return NextResponse.json({ error: "LLM API key not configured. Please set GITHUB_TOKEN environment variable." }, { status: 500 })
    }

    const { skillLevel = "beginner", goals = [], sports = [], frequency = "moderate", workoutType = "mixed", name = "user" } = profile

    const goalsText = goals.length > 0 ? ` Their fitness goals are: ${goals.join(", ")}.` : ""
    const sportsText = sports.length > 0 ? ` They practice: ${sports.join(", ")}.` : ""
    
    const prompt = `Generate a personalized workout plan for ${name || "a user"} who is at ${skillLevel} fitness level, trains ${frequency}, prefers ${workoutType} workouts.${goalsText}${sportsText}

Generate 3-5 specific exercises that are appropriate for their level and goals. For each exercise, provide:
1. Exercise name (be specific, e.g., "Bodyweight Squats", "Sun Salutation Sequence", "High-Intensity Jumping Jacks")
2. A brief description (one sentence)
3. Why this exercise fits their profile

Format the response as a JSON array with this exact structure:
[
  {
    "id": "unique-id",
    "name": "Exercise Name",
    "description": "Brief description",
    "reason": "Why this exercise fits",
    "color": "bg-emerald-600"
  }
]

Use different colors for variety: bg-emerald-600, bg-blue-600, bg-orange-600, bg-purple-600, bg-pink-600
Return ONLY the JSON array, no additional text.`

    // Create AbortController for timeout
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), 60000) // 60 second timeout

    let response: Response
    try {
      response = await fetch(`${endpoint}/chat/completions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          model,
          messages: [
            {
              role: "system",
              content:
                "You are a professional fitness coach creating personalized workout plans. Always respond with valid JSON arrays only, no markdown formatting, no code blocks, just the raw JSON array.",
            },
            {
              role: "user",
              content: prompt,
            },
          ],
          temperature: 0.7,
          max_tokens: 2048,
        }),
        signal: controller.signal,
      })
      clearTimeout(timeoutId)
    } catch (fetchError: any) {
      clearTimeout(timeoutId)
      if (fetchError.name === "AbortError") {
        return NextResponse.json({ error: "Request timeout. The API took too long to respond." }, { status: 504 })
      }
      throw fetchError
    }

    if (!response.ok) {
      const error = await response.text()
      console.error("[v0] LLM API error:", error)
      return NextResponse.json({ error: "Failed to generate exercises" }, { status: response.status })
    }

    const data = await response.json()
    let exercisesText = data.choices?.[0]?.message?.content || "[]"
    
    // Clean up the response - remove markdown code blocks if present
    exercisesText = exercisesText.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim()
    
    try {
      const exercises = JSON.parse(exercisesText)
      
      // Validate and ensure proper structure
      if (!Array.isArray(exercises)) {
        throw new Error("Response is not an array")
      }
      
      // Ensure each exercise has required fields
      const validatedExercises = exercises.map((ex: any, index: number) => ({
        id: ex.id || `exercise-${index}`,
        name: ex.name || "Exercise",
        description: ex.description || "Personalized exercise for you",
        reason: ex.reason || "Recommended based on your profile",
        color: ex.color || ["bg-emerald-600", "bg-blue-600", "bg-orange-600", "bg-purple-600", "bg-pink-600"][index % 5],
      }))
      
      return NextResponse.json({ exercises: validatedExercises })
    } catch (parseError) {
      console.error("[v0] JSON parse error:", parseError, "Raw response:", exercisesText)
      return NextResponse.json({ error: "Failed to parse exercise recommendations" }, { status: 500 })
    }
  } catch (error) {
    console.error("[v0] API error:", error)
    return NextResponse.json({ error: "Internal server error" }, { status: 500 })
  }
}

