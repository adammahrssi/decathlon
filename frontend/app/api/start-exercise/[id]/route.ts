import { type NextRequest, NextResponse } from "next/server"
import { spawn } from "child_process"
import path from "path"

export async function GET(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    const exerciseId = params.id // squat, yoga, jumpjacks

    // Map exercise name → python file
    // ONLY these three exercises - directly calls Python files, NO LLM
    const scriptMap: Record<string, string> = {
      squat: "squat.py",
      yoga: "yoga.py",
      jumpjacks: "jumpjacks.py",
    }

    // Check if exercise exists
    const scriptName = scriptMap[exerciseId]
    if (!scriptName) {
      return NextResponse.json(
        { error: `Invalid exercise. Only 'squat', 'yoga', or 'jumpjacks' are allowed.` },
        { status: 400 }
      )
    }

    // Build full path to script
    const scriptPath = path.join(process.cwd(), "scripts", scriptName)

    // Security check: ensure the script path is in the scripts folder
    const scriptsDir = path.join(process.cwd(), "scripts")
    if (!scriptPath.startsWith(scriptsDir)) {
      return NextResponse.json({ error: "Invalid script path" }, { status: 400 })
    }

    console.log(`[START-EXERCISE] Starting ${exerciseId} exercise with Python script: ${scriptPath}`)

    // Determine Python command based on platform
    const pythonCommand = process.platform === "win32" ? "python" : "python3"

    // Spawn Python process to run the script
    const pythonProcess = spawn(pythonCommand, [scriptPath], {
      cwd: path.join(process.cwd(), "scripts"),
      detached: true, // Detach so it can run independently
      stdio: ["ignore", "pipe", "pipe"], // Ignore stdin, pipe stdout and stderr
    })

    // Handle process output
    pythonProcess.stdout?.on("data", (data) => {
      console.log(`[${exerciseId}] stdout:`, data.toString())
    })

    pythonProcess.stderr?.on("data", (data) => {
      console.log(`[${exerciseId}] stderr:`, data.toString())
    })

    pythonProcess.on("error", (error) => {
      console.error(`[${exerciseId}] Failed to start process:`, error)
    })

    pythonProcess.on("exit", (code, signal) => {
      if (code !== null) {
        console.log(`[${exerciseId}] Process exited with code ${code}`)
      }
      if (signal !== null) {
        console.log(`[${exerciseId}] Process killed with signal ${signal}`)
      }
    })

    // Unref the process so Node.js can exit even if Python script is running
    pythonProcess.unref()

    // Return success immediately (don't wait for script to finish)
    return NextResponse.json({
      success: true,
      message: `${exerciseId} exercise started - Camera window should open shortly`,
      script: scriptName,
      pid: pythonProcess.pid,
    })
  } catch (error: any) {
    console.error("API error:", error)
    return NextResponse.json(
      {
        error: "Internal server error",
        details: error.message,
      },
      { status: 500 }
    )
  }
}

