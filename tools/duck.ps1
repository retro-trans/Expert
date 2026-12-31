param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Actions)
$ErrorActionPreference='Stop'
$root=Join-Path $PSScriptRoot '..\work\emulator\duck'
$portable=Join-Path $root 'portable'
if ($Actions[0] -eq 'setup') {
    $source = if ($env:EXPERT_DUCK_SOURCE) { $env:EXPERT_DUCK_SOURCE } else { 'E:\Emu\DuckStationAI' }
    if (Test-Path -LiteralPath $root) {throw 'Private profile already exists'}
    New-Item -ItemType Directory -Path $portable | Out-Null
    Copy-Item "$source\*.py","$source\*.md" $root
    Get-ChildItem "$source\portable" -File | Where-Object Extension -In '.dll','.ini','.txt','.exe','.conf' | Copy-Item -Destination $portable
    foreach ($dir in 'QtPlugins','resources','bios','translations') {Copy-Item -Recurse "$source\portable\$dir" $portable}
    $ini=Join-Path $portable 'settings.ini'
    $cfg=(Get-Content $ini -Raw) -replace '(?m)^(Backend|OutputVolume|FastForwardVolume|OutputMuted) = .*\r?\n',''
    $cfg.Replace('[Audio]',"[Audio]`nBackend = Null`nOutputVolume = 0`nFastForwardVolume = 0`nOutputMuted = true") | Set-Content $ini
    return
}
$pidFile=Join-Path $root 'pid'
if (Test-Path $pidFile) {
    $proc=Get-Process -Id (Get-Content $pidFile) -ErrorAction SilentlyContinue
    if ($proc -and $proc.Path -ne (Resolve-Path "$portable\duckstation-qt-x64-ReleaseLTCG.exe").Path) { throw 'PID is not the project emulator' }
}
if ($Actions[0] -eq 'start') {
    $cfg=Get-Content "$portable\settings.ini" -Raw
    foreach ($line in 'Backend = Null','OutputMuted = true','OutputVolume = 0','FastForwardVolume = 0') {
        if (-not $cfg.Contains($line)) {throw "Check audio setting $line"}
    }
    $Actions=@('start','--debug',(Resolve-Path "$PSScriptRoot\..\work\output\Expert (English) v0.8.0.cue").Path)
}
if (-not $env:EXPERT_GDB_PORT) {$env:EXPERT_GDB_PORT='24681'}
py -3.11 -c "import os,sys,runpy;sys.path.insert(0,sys.argv.pop(1));import debugger;debugger.PORT=int(os.environ['EXPERT_GDB_PORT']);runpy.run_module('duck',run_name='__main__')" $root @Actions
exit $LASTEXITCODE
