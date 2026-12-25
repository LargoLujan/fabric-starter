# Steps 1 and 2 of the guide, on a Windows that has never had Claude Code. The lines come out of the guide itself: what is tested is what people paste.
# It installs programs on the computer where it runs. It is for GitHub: .github/workflows/install.yml
$ErrorActionPreference = 'Continue'  # as in anybody's terminal
$guide = Get-Content "$PSScriptRoot/../guide/en.md" -Raw -Encoding UTF8
$look, $programs, $rest = [regex]::Matches($guide, '(?s)```powershell\r?\n(.+?)\r?\n```') | Select-Object -First 3 | ForEach-Object { $_.Groups[1].Value }

'== Step 1: what this computer has'
$before = Invoke-Expression $look
$before
if ($before -notcontains 'claude: missing') { throw 'This Windows already has Claude Code: here the test proves nothing.' }

'== Step 2: the programs. What is already there is taken out of the line, as the guide says'
foreach ($had in ('git', 'Git.Git'), ('python', 'Python.Python.3.12')) {
    if ($before -match "^$($had[0]): you have it") { $programs = $programs.Replace(" $($had[1])", '') }
}
$yes = '--accept-source-agreements --accept-package-agreements --disable-interactivity'  # what a person answers
"> $programs"
Invoke-Expression "$programs $yes"

'== VS Code is closed and opened again: a new terminal reads the PATH of Windows'
$env:Path = ('Machine', 'User' | ForEach-Object { [Environment]::GetEnvironmentVariable('Path', $_) }) -join ';'

'== Step 2: the Fabric CLI and the guide'
foreach ($line in $rest -split '\r?\n') {
    if ($line -eq 'fab auth login') { continue }  # signing in needs a person
    "> $line"
    Invoke-Expression $line
}

'== The line of step 1 again: all four have to be there'
$after = Invoke-Expression $look
$after
Get-Command claude, git, python, pip, fab -ErrorAction SilentlyContinue | Format-Table Name, Source -AutoSize
$wrong = @($after | Where-Object { $_ -notmatch ': you have it' })
$guides = claude plugin list | Out-String
$guides
if ($guides -notmatch 'fabric-starter@fabric-starter') { $wrong += 'the guide: missing' }
claude plugin validate "$PSScriptRoot/.." --strict
if ($LASTEXITCODE) { $wrong += 'the guide of this folder: not valid' }
if ($wrong) { throw ($wrong -join '; ') }
'== Everything is there'
