param([Parameter(Mandatory=$true)][string]$TextPath,
      [Parameter(Mandatory=$true)][string]$WavePath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$voice = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voice.SelectVoice('Microsoft Zira Desktop')
    $voice.Rate = 0
    $voice.Volume = 100
    $voice.SetOutputToWaveFile($WavePath)
    $voice.Speak([System.IO.File]::ReadAllText($TextPath, [System.Text.Encoding]::UTF8))
} finally {
    $voice.Dispose()
}
