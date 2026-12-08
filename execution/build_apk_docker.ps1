# Compila el APK dentro de Docker (reproduce el CI en local, aislado del build nativo).
#   .\execution\build_apk_docker.ps1            # construye la imagen si falta y compila
#   .\execution\build_apk_docker.ps1 -Rebuild   # fuerza reconstruir la imagen
# Salida: .tmp\docker-apk\*.apk
param([switch]$Rebuild)
$ErrorActionPreference = 'Continue'   # docker escribe progreso en stderr (Regla de Oro 20)
$root  = Split-Path $PSScriptRoot -Parent
$image = 'owd-android-builder:1'
$out   = Join-Path $root '.tmp\docker-apk'

docker version --format '{{.Server.Version}}' *> $null
if ($LASTEXITCODE -ne 0) { Write-Host 'Docker no responde: inicia Docker Desktop.'; exit 1 }

docker image inspect $image *> $null
if ($Rebuild -or $LASTEXITCODE -ne 0) {
    Write-Host "Construyendo imagen $image ..."
    docker build -t $image -f (Join-Path $root 'docker\android-builder.Dockerfile') (Join-Path $root 'docker')
    if ($LASTEXITCODE -ne 0) { Write-Host 'Fallo al construir la imagen.'; exit 1 }
}

New-Item -ItemType Directory -Force $out | Out-Null
Remove-Item (Join-Path $out '*.apk') -Force -ErrorAction SilentlyContinue
docker volume create owd-gradle-cache *> $null

# Codigo en solo-lectura; se copia (sin build/ ni .gradle del host) y se compila en /work.
$cmd = 'tar -C /src --exclude=./app/build --exclude=./build --exclude=./.gradle --exclude=./local.properties -cf - . | tar -C /work -xf - ' +
       '&& chmod +x gradlew && ./gradlew assembleDebug --no-daemon --console=plain ' +
       '&& cp app/build/outputs/apk/debug/*.apk /out/'
docker run --rm `
    -v "${root}\client-android:/src:ro" `
    -v "${out}:/out" `
    -v owd-gradle-cache:/root/.gradle `
    $image bash -c $cmd
$code = $LASTEXITCODE
Get-ChildItem (Join-Path $out '*.apk') -ErrorAction SilentlyContinue |
    ForEach-Object { Write-Host ("APK Docker: {0} ({1:N2} MB)" -f $_.FullName, ($_.Length / 1MB)) }
exit $code
