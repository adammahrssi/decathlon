import { type NextRequest, NextResponse } from "next/server"

export async function POST(request: NextRequest) {
  try {
    const { exercise, exerciseDescription, userLevel = "beginner", goals = [] } = await request.json()

    // Use environment variables for LLM configuration
    const endpoint = process.env.GITHUB_MODELS_ENDPOINT || "https://models.github.ai/inference"
    const model = process.env.LLM_MODEL || "meta/Llama-4-Scout-17B-16E-Instruct"
    const token = process.env.GITHUB_TOKEN

    if (!token) {
      return NextResponse.json({ error: "LLM API key not configured" }, { status: 500 })
    }

    // Use provided exercise description or fallback to exercise name
    const exerciseDesc = exerciseDescription || exercise || "this exercise"

    const goalsText = goals.length > 0 ? ` Their fitness goals are: ${goals.join(", ")}.` : ""
    const prompt = `Generate clear, step-by-step personalized instructions for a ${userLevel} level person doing ${exerciseDesc}.${goalsText} Include:
1. Pre-exercise warm-up (1-2 items)
2. Step-by-step form instructions (4-5 steps)
3. Common mistakes to avoid (2-3 points)
4. Breathing technique
5. Progression tips for next time
Format as numbered list. Be concise and actionable.`

    const response = await fetch(`${endpoint}/chat/completions`, {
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
              "You are a professional fitness coach providing personalized, safe exercise instructions based on user fitness level and goals. Be encouraging and practical.",
          },
          {
            role: "user",
            content: prompt,
          },
        ],
        temperature: 0.7,
        max_tokens: 1024,
      }),
    })

    if (!response.ok) {
      const error = await response.text()
      console.error("[v0] LLM API error:", error)
      return NextResponse.json({ error: "Failed to generate instructions" }, { status: response.status })
    }

    const data = await response.json()
    const instructions = data.choices?.[0]?.message?.content || ""

    return NextResponse.json({ instructions })
  } catch (error) {
    console.error("[v0] API error:", error)
    return NextResponse.json({ error: "Internal server error" }, { status: 500 })
  }
}
