# Helper script to create Git Worktrees for parallel dual-agent execution
param (
    [string]$AgentName = "agent-3d-pipeline",
    [string]$Branch = "feat/3d-pipeline"
)

$targetDir = Join-Path (Get-Item ..).FullName "mahabharat-$AgentName"
Write-Host "Creating worktree at $targetDir for branch $Branch..."

if (-not (Test-Path $targetDir)) {
    git worktree add $targetDir -b $Branch
    Write-Host "Worktree created successfully."
    Write-Host "You can now open $targetDir in a separate Antigravity IDE window or terminal for simultaneous work!"
} else {
    Write-Host "Worktree path $targetDir already exists."
}
