# Cria a chave que assina o RUN by MR e ajuda a cadastrar os dois segredos no GitHub.
# Tudo acontece neste computador: nada sai daqui pela internet, a nao ser o que voce mesmo colar no GitHub.
& {
  $ErrorActionPreference = 'Stop'
  $pasta = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Chave RUN by MR'
  $arquivo = Join-Path $pasta 'run-by-mr.p12'
  $nota = Join-Path $pasta 'SENHA E INSTRUCOES.txt'
  if ((Test-Path $arquivo) -and (Test-Path $nota)) {
    Write-Host "A chave ja existe em $pasta. Vou usar a mesma, sem criar outra." -ForegroundColor Yellow
    $senha = ((Get-Content $nota) | Where-Object { $_ -like 'Senha: *' } | Select-Object -First 1).Substring(7)
  } elseif (Test-Path $arquivo) {
    Write-Host "Encontrei a chave em $pasta, mas nao a senha. Parei para nao apagar nada." -ForegroundColor Red
    return
  } else {
    New-Item -ItemType Directory -Force $pasta | Out-Null
    $b = New-Object byte[] 24
    $r = [Security.Cryptography.RandomNumberGenerator]::Create(); $r.GetBytes($b); $r.Dispose()
    $senha = -join ($b | ForEach-Object { $_.ToString('x2') })
    # A senha fica gravada antes da chave: uma chave sem senha nao serve para nada.
    Set-Content -Path $nota -Encoding UTF8 -Value @(
      'Chave que assina o RUN by MR (Android).',
      '',
      "Senha: $senha",
      '',
      'Guarde uma copia desta pasta em outro lugar, como um pen drive.',
      'Sem a chave e a senha, o app instalado nao recebe mais atualizacao.',
      'Nao envie estes arquivos a ninguem.')
    Write-Host 'Criando a chave (pode levar alguns segundos)...'
    $c = New-SelfSignedCertificate -Type Custom -Subject 'CN=MR Group, O=MR Group, C=BR' -FriendlyName 'run-by-mr' -KeyAlgorithm RSA -KeyLength 4096 -HashAlgorithm SHA256 -KeyUsage DigitalSignature -KeyExportPolicy Exportable -NotAfter (Get-Date).AddYears(50) -CertStoreLocation 'Cert:\CurrentUser\My'
    try {
      $p = ConvertTo-SecureString $senha -AsPlainText -Force
      Export-PfxCertificate -Cert $c -FilePath $arquivo -Password $p -ChainOption EndEntityCertOnly | Out-Null
    } finally {
      Remove-Item "Cert:\CurrentUser\My\$($c.Thumbprint)" -DeleteKey
    }
    Write-Host "Chave criada em $pasta" -ForegroundColor Green
  }
  $segredos = @(
    @('MR_KEYSTORE_B64', [Convert]::ToBase64String([IO.File]::ReadAllBytes($arquivo))),
    @('MR_KEYSTORE_PASSWORD', $senha))
  foreach ($s in $segredos) {
    Write-Host ''
    Write-Host "Segredo $($s[0])" -ForegroundColor Cyan
    Start-Process 'https://github.com/MR-Group-Apps/apps/settings/secrets/actions/new'
    Set-Clipboard $s[0]
    Read-Host '1. No GitHub, cole (Ctrl+V) no campo Name. Depois volte aqui e aperte Enter' | Out-Null
    Set-Clipboard $s[1]
    Read-Host '2. Cole (Ctrl+V) no campo Secret e clique em Add secret. Depois volte aqui e aperte Enter' | Out-Null
  }
  Set-Clipboard ' '
  Write-Host ''
  Write-Host 'Pronto. Guarde uma copia da pasta da chave em outro lugar, como um pen drive.' -ForegroundColor Green
  Start-Process $pasta
}
