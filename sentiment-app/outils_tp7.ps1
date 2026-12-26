function Send-Json {
    param([string]$Uri, [hashtable]$Body)
    $json = ConvertTo-Json -InputObject $Body -Compress
    $utf8 = [Text.Encoding]::UTF8.GetBytes($json)
    Invoke-RestMethod -Uri $Uri -Method Post -ContentType 'application/json; charset=utf-8' -Body $utf8
}

function Get-RagStats {
    param([string]$ApiUrl = 'http://127.0.0.1:8000')
    Invoke-RestMethod -Uri "$ApiUrl/v1/rag/stats"
}

function Ask-Rag {
    param(
        [Parameter(Mandatory, Position=0)][string]$Question,
        [string]$Tp,
        [ValidateRange(1, 8)][int]$K = 4,
        [switch]$Brut,
        [string]$ApiUrl = 'http://127.0.0.1:8000'
    )
    $body = @{ question = $Question; k = $K }
    if ($Tp) { $body.tp = $Tp }
    $resultat = Send-Json -Uri "$ApiUrl/v1/rag/ask" -Body $body
    if ($Brut) { return ($resultat | ConvertTo-Json -Depth 8) }
    Write-Output $resultat.reponse
    foreach ($citation in $resultat.citations) {
        Write-Output "[$($citation.source) | $($citation.section)] $($citation.extrait)"
    }
}

function Test-Ollama {
    param([string]$OllamaUrl = 'http://127.0.0.1:11434/v1')
    Invoke-RestMethod -Uri "$OllamaUrl/models"
}

function Ask-Llm {
    param([Parameter(Mandatory, Position=0)][string]$Question,
          [string]$Modele = 'qwen2.5:3b')
    $reponse = Send-Json -Uri 'http://127.0.0.1:11434/v1/chat/completions' -Body @{
        model = $Modele
        messages = @(@{ role = 'user'; content = $Question })
        temperature = 0
    }
    $reponse.choices[0].message.content
}
